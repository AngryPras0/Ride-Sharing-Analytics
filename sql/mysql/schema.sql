-- MySQL 8.0+ (optional alternate deployment; execute on a fresh local schema).
-- This script intentionally does not drop or overwrite any existing tables.
CREATE DATABASE IF NOT EXISTS ridesharing_portfolio CHARACTER SET utf8mb4;
USE ridesharing_portfolio;
CREATE TABLE IF NOT EXISTS Drivers (
 DriverID VARCHAR(32) PRIMARY KEY, Name VARCHAR(100), JoinDate DATE, City VARCHAR(100),
 VehicleType VARCHAR(50), TotalRides DOUBLE, AvgRating DOUBLE, IsActive TINYINT
);
CREATE TABLE IF NOT EXISTS Users (
 UserID VARCHAR(32), Name VARCHAR(100), JoinDate DATE, City VARCHAR(100),
 ReferralUsed VARCHAR(12), TotalRides DOUBLE, INDEX ix_users_id (UserID)
);
CREATE TABLE IF NOT EXISTS Rides (
 RideID VARCHAR(32) PRIMARY KEY, RideDate DATE, UserID VARCHAR(32), DriverID VARCHAR(32),
 Start_Location VARCHAR(100), End_Location VARCHAR(100), Distance_km DOUBLE, Duration_min DOUBLE,
 Fare DOUBLE, Tip DOUBLE, Rating DOUBLE, PaymentMethod VARCHAR(50), Status VARCHAR(50),
 INDEX ix_ride_user (UserID), INDEX ix_ride_driver (DriverID), INDEX ix_ride_date (RideDate),
 FOREIGN KEY (DriverID) REFERENCES Drivers(DriverID)
);
CREATE TABLE IF NOT EXISTS Payments (
 PaymentID VARCHAR(32) PRIMARY KEY, RideID VARCHAR(32), Amount DOUBLE, PaymentDate DATE,
 PaymentMethod VARCHAR(50), PromoApplied VARCHAR(12), Status VARCHAR(50),
 FOREIGN KEY (RideID) REFERENCES Rides(RideID)
);
CREATE TABLE IF NOT EXISTS SupportTickets (
 TicketID VARCHAR(32) PRIMARY KEY, UserID VARCHAR(32), RideID VARCHAR(32), IssueType VARCHAR(100),
 OpenDate DATE, CloseDate DATE, Status VARCHAR(50), INDEX ix_ticket_user (UserID),
 FOREIGN KEY (RideID) REFERENCES Rides(RideID)
);
-- Users intentionally has no unique UserID constraint; source duplicates and unmatched IDs are retained.
