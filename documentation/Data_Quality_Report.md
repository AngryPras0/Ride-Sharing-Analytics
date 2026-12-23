# Data quality assessment

Synthetic source; all populated records retained. Only fully empty worksheet rows excluded. Dates converted from Excel serials to ISO dates; numeric fields parsed; text trimmed. No imputation, populated-row deduplication or outlier removal.

## Rides: 5200 physical rows, 5200 populated, 0 empty excluded
Exact duplicate populated rows: 0; duplicate key rows: 0; null keys: 0
Nulls before/after: RideID 0/0; RideDate 0/0; UserID 0/0; DriverID 0/0; Start_Location 0/0; End_Location 0/0; Distance_km 0/0; Duration_min 0/0; Fare 0/0; Tip 0/0; Rating 0/0; PaymentMethod 0/0; Status 0/0
## Drivers: 999 physical rows, 320 populated, 679 empty excluded
Exact duplicate populated rows: 0; duplicate key rows: 0; null keys: 0
Nulls before/after: DriverID 0/0; Name 0/0; JoinDate 0/0; City 0/0; VehicleType 0/0; TotalRides 0/0; AvgRating 0/0; IsActive 0/0
## Users: 2277 physical rows, 1200 populated, 1077 empty excluded
Exact duplicate populated rows: 0; duplicate key rows: 598; null keys: 0
Nulls before/after: UserID 0/0; Name 0/0; JoinDate 0/0; City 0/0; ReferralUsed 0/0; TotalRides 0/0
## Payments: 2200 physical rows, 2200 populated, 0 empty excluded
Exact duplicate populated rows: 0; duplicate key rows: 0; null keys: 0
Nulls before/after: PaymentID 0/0; RideID 0/0; Amount 0/0; PaymentDate 0/0; PaymentMethod 0/0; PromoApplied 0/0; Status 0/0
## SupportTickets: 999 physical rows, 240 populated, 759 empty excluded
Exact duplicate populated rows: 0; duplicate key rows: 0; null keys: 0
Nulls before/after: TicketID 0/0; UserID 0/0; RideID 0/0; IssueType 0/0; OpenDate 0/0; CloseDate 0/0; Status 0/0
## Relationships and validity
Rides UserID -> Users UserID: 1295 of 5200 non-null references unmatched
Rides DriverID -> Drivers DriverID: 0 of 5200 non-null references unmatched
Payments RideID -> Rides RideID: 0 of 2200 non-null references unmatched
SupportTickets RideID -> Rides RideID: 0 of 240 non-null references unmatched
SupportTickets UserID -> Users UserID: 53 of 240 non-null references unmatched
Distinct duplicated UserIDs: 349; affected user rows: 947
Rides whose UserID is ambiguous: 2228
Payments before linked ride date: 1112 of 2200 matched payments
Tickets with user different from linked ride: 239 of 240
Non-resolved tickets with a close date: 57
Ticket closes preceding opens: 0
Distance_km: min 2.50, max 2266.00, IQR fences -837.93 to 2735.48, flagged 0 (retained)
Duration_min: min 11.00, max 2883.00, IQR fences -847.00 to 2985.00, flagged 0 (retained)
Fare: min 111.00, max 50000.00, IQR fences -16909.88 to 58103.12, flagged 0 (retained)
Tip: min 0.01, max 99.99, IQR fences -50.50 to 149.53, flagged 0 (retained)
Rating: min 1.00, max 5.00, IQR fences -1.00 to 7.00, flagged 0 (retained)
Ride date range: 2025-01-30 to 2025-07-31
SQLite versus pandas: completed ride count 4690 and completed fare sum 92152074.00 reconciled within 0.01.