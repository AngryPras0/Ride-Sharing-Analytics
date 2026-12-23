-- MySQL 8.0 adaptation; run after schema and CSV imports. Counts use ride grain unless stated; completed fare excludes tip.
-- UserID is not unique; do not join Rides directly to Users without aggregation.
USE ridesharing_portfolio;
-- Reusable completed ride view
CREATE OR REPLACE VIEW CompletedRides AS SELECT * FROM Rides WHERE Status = 'Completed';
-- 01 Which user records joined in 2024 and used referral? Duplicate IDs retained.
SELECT * FROM Users WHERE CAST(YEAR(JoinDate) AS CHAR) = '2024' AND upper(ReferralUsed) = 'YES' ORDER BY JoinDate, UserID;
-- 02 Which completed rides over 30 km used Wallet on the ride record?
SELECT * FROM CompletedRides WHERE Distance_km > 30 AND PaymentMethod = 'Wallet' ORDER BY Distance_km DESC;
-- 03 How many sample rides are associated with each driver, including zero?
SELECT d.DriverID, d.Name, COUNT(r.RideID) AS rides FROM Drivers d LEFT JOIN Rides r ON r.DriverID=d.DriverID GROUP BY d.DriverID,d.Name ORDER BY rides DESC,d.DriverID;
-- 04 Which drivers have no completed ride in the 60 days ending at the latest observed ride date?
SELECT d.DriverID,d.Name,d.City FROM Drivers d WHERE NOT EXISTS (SELECT 1 FROM CompletedRides r WHERE r.DriverID=d.DriverID AND r.RideDate >= DATE_SUB((SELECT MAX(RideDate) FROM Rides), INTERVAL 60 DAY) AND r.RideDate <= (SELECT MAX(RideDate) FROM Rides)) ORDER BY d.DriverID;
-- 05 Unresolved tickets with user name and ride date. Ambiguous names are not arbitrarily selected.
SELECT t.TicketID,t.UserID,COALESCE(u.Name,'[unmatched]') AS UserName,r.RideDate,t.IssueType,CASE WHEN t.UserID=r.UserID THEN 'match' ELSE 'mismatch' END AS RideUserCheck FROM SupportTickets t LEFT JOIN (SELECT UserID,CASE WHEN COUNT(*)=1 THEN MIN(Name) ELSE '[ambiguous]' END AS Name FROM Users GROUP BY UserID) u ON u.UserID=t.UserID LEFT JOIN Rides r ON r.RideID=t.RideID WHERE t.Status<>'Resolved' ORDER BY t.TicketID;
-- 06 Average fare by driver vehicle type across all ride statuses
SELECT d.VehicleType,COUNT(*) AS rides,AVG(r.Fare) AS avg_fare FROM Rides r JOIN Drivers d ON d.DriverID=r.DriverID GROUP BY d.VehicleType ORDER BY avg_fare DESC;
-- 07 Completed rides by pickup city and ride payment method
SELECT Start_Location AS city,PaymentMethod,COUNT(*) AS completed_rides FROM CompletedRides GROUP BY Start_Location,PaymentMethod ORDER BY city,completed_rides DESC;
-- 08 Average distance and duration per driver across all statuses
SELECT DriverID,COUNT(*) AS rides,AVG(Distance_km) AS avg_km,AVG(Duration_min) AS avg_minutes FROM Rides GROUP BY DriverID ORDER BY DriverID;
-- 09 Highest average ride-level tip-to-fare ratio; positive fares only
SELECT DriverID,COUNT(*) AS rides,AVG(Tip/Fare) AS avg_tip_to_fare FROM Rides WHERE Fare>0 GROUP BY DriverID ORDER BY avg_tip_to_fare DESC,DriverID;
-- 10 Ticket issue counts by linked ride pickup city, not ambiguous customer city
SELECT r.Start_Location AS city,t.IssueType,COUNT(*) AS tickets FROM SupportTickets t JOIN Rides r ON r.RideID=t.RideID GROUP BY r.Start_Location,t.IssueType ORDER BY city,tickets DESC;
-- 11 Rank drivers in home city by completed sample rides
WITH counts AS (SELECT d.DriverID,d.Name,d.City,COUNT(r.RideID) AS completed FROM Drivers d LEFT JOIN CompletedRides r ON r.DriverID=d.DriverID GROUP BY d.DriverID,d.Name,d.City) SELECT *,RANK() OVER(PARTITION BY City ORDER BY completed DESC) AS city_rank FROM counts ORDER BY City,city_rank,DriverID;
-- 12 Cumulative completed fare per user ID, stable ordering for same-day rides
SELECT UserID,RideID,RideDate,Fare,SUM(Fare) OVER(PARTITION BY UserID ORDER BY RideDate,RideID ROWS UNBOUNDED PRECEDING) AS cumulative_fare FROM CompletedRides ORDER BY UserID,RideDate,RideID;
-- 13 Latest observed ride date per user ID, regardless of status
SELECT UserID,MAX(RideDate) AS last_ride FROM Rides GROUP BY UserID ORDER BY UserID;
-- 14 Running mean fare per user ID through each ride, all statuses
SELECT UserID,RideID,RideDate,Fare,AVG(Fare) OVER(PARTITION BY UserID ORDER BY RideDate,RideID ROWS UNBOUNDED PRECEDING) AS running_avg_fare FROM Rides ORDER BY UserID,RideDate,RideID;
-- 15 Which ticket user IDs never tipped on any linked ride? Unmatched IDs are retained.
SELECT DISTINCT t.UserID FROM SupportTickets t WHERE NOT EXISTS (SELECT 1 FROM Rides r WHERE r.UserID=t.UserID AND r.Tip>0) ORDER BY t.UserID;
-- 16 Which drivers improved their monthly average rating in each of the last three consecutive observed months? All statuses.
WITH monthly AS (SELECT DriverID,DATE_FORMAT(RideDate,'%Y-%m') AS month,AVG(Rating) AS avg_rating FROM Rides GROUP BY DriverID,DATE_FORMAT(RideDate,'%Y-%m')), lagged AS (SELECT *,LAG(month,1) OVER(PARTITION BY DriverID ORDER BY month) AS prev_month,LAG(month,2) OVER(PARTITION BY DriverID ORDER BY month) AS prev2_month,LAG(avg_rating,1) OVER(PARTITION BY DriverID ORDER BY month) AS prev_rating,LAG(avg_rating,2) OVER(PARTITION BY DriverID ORDER BY month) AS prev2_rating FROM monthly) SELECT DriverID,prev2_month,prev2_rating,prev_month,prev_rating,month,avg_rating FROM lagged WHERE month=DATE_FORMAT((SELECT MAX(RideDate) FROM Rides),'%Y-%m') AND prev_month=DATE_FORMAT(DATE_SUB((SELECT MAX(RideDate) FROM Rides), INTERVAL 1 MONTH), '%Y-%m') AND prev2_month=DATE_FORMAT(DATE_SUB((SELECT MAX(RideDate) FROM Rides), INTERVAL 2 MONTH), '%Y-%m') AND avg_rating>prev_rating AND prev_rating>prev2_rating ORDER BY DriverID;
-- 17 Top three pickup cities by completed fare, excluding tips
SELECT city,ride_count,fare FROM (SELECT Start_Location AS city,COUNT(*) AS ride_count,SUM(Fare) AS fare FROM CompletedRides GROUP BY Start_Location) AS city_summary ORDER BY fare DESC,city LIMIT 3;
-- 18 Completed rides starting in the driver home city, including zero
SELECT d.DriverID,d.City,COUNT(r.RideID) AS home_city_completed FROM Drivers d LEFT JOIN CompletedRides r ON r.DriverID=d.DriverID AND r.Start_Location=d.City GROUP BY d.DriverID,d.City ORDER BY home_city_completed DESC,d.DriverID;
-- 19 Most common vehicle type among driver records with lifetime TotalRides over 1000
WITH counts AS (SELECT VehicleType,COUNT(*) AS drivers FROM Drivers WHERE TotalRides>1000 GROUP BY VehicleType), ranked AS (SELECT *,DENSE_RANK() OVER(ORDER BY drivers DESC) AS driver_rank FROM counts) SELECT VehicleType,drivers FROM ranked WHERE driver_rank=1;
-- 20 User IDs with more than five sample rides and no successful linked payment
SELECT r.UserID,COUNT(*) AS rides FROM Rides r GROUP BY r.UserID HAVING COUNT(*)>5 AND NOT EXISTS (SELECT 1 FROM Rides rr JOIN Payments p ON p.RideID=rr.RideID WHERE rr.UserID=r.UserID AND p.Status='Success') ORDER BY rides DESC,r.UserID;
-- 21 Highest average ride-level fare per minute for rides over 10 km, positive duration
SELECT DriverID,COUNT(*) AS rides,AVG(Fare/Duration_min) AS avg_fare_per_minute FROM Rides WHERE Distance_km>10 AND Duration_min>0 GROUP BY DriverID ORDER BY avg_fare_per_minute DESC,DriverID;
