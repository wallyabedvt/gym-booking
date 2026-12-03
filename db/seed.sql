-- Demo timestamps are relative to @now, which the loader sets from the app clock
-- (app.config["NOW"]) so seed data and app-written data share one time zone.
-- Loading by hand in MySQL: first run  SET @now = '<your local date and time>'  (as its own statement).

INSERT INTO class_types (name, description, status) VALUES
    ('Yoga', 'Mobility and beginner-friendly yoga practice', 'active'),
    ('Spin', 'Indoor cycling intervals', 'active'),
    ('Strength', 'Full-body strength training', 'active');

INSERT INTO instructors (name, phone, email, status) VALUES
    ('Maya Chen', '555-0101', 'maya@example.com', 'active'),
    ('Jordan Blake', '555-0102', 'jordan@example.com', 'active'),
    ('Sam Rivera', NULL, NULL, 'inactive');

INSERT INTO members (name, phone, email, status) VALUES
    ('Alex Morgan', '555-0201', 'alex@example.com', 'active'),
    ('Priya Shah', '555-0202', NULL, 'active'),
    ('Diego Torres', NULL, 'diego@example.com', 'active'),
    ('Taylor Kim', '555-0204', NULL, 'active'),
    ('Morgan Lee', NULL, 'morgan@example.com', 'inactive');

INSERT INTO class_sessions
    (class_type_id, instructor_id, start_at, end_at, capacity, status)
SELECT ct.id, i.id,
       DATE_ADD(@now, INTERVAL 1 DAY),
       DATE_ADD(@now, INTERVAL 1 DAY) + INTERVAL 60 MINUTE,
       3, 'scheduled'
FROM class_types ct CROSS JOIN instructors i
WHERE ct.name = 'Yoga' AND i.name = 'Maya Chen';

INSERT INTO class_sessions
    (class_type_id, instructor_id, start_at, end_at, capacity, status)
SELECT ct.id, i.id,
       DATE_ADD(@now, INTERVAL 2 DAY),
       DATE_ADD(@now, INTERVAL 2 DAY) + INTERVAL 45 MINUTE,
       4, 'scheduled'
FROM class_types ct CROSS JOIN instructors i
WHERE ct.name = 'Spin' AND i.name = 'Jordan Blake';

INSERT INTO class_sessions
    (class_type_id, instructor_id, start_at, end_at, capacity, status)
SELECT ct.id, i.id,
       DATE_ADD(@now, INTERVAL 3 DAY),
       DATE_ADD(@now, INTERVAL 3 DAY) + INTERVAL 75 MINUTE,
       2, 'scheduled'
FROM class_types ct CROSS JOIN instructors i
WHERE ct.name = 'Strength' AND i.name = 'Maya Chen';

INSERT INTO bookings
    (member_id, session_id, status, is_confirmed_extra, booked_at)
SELECT m.id, s.id, 'active', FALSE, @now
FROM members m CROSS JOIN class_sessions s
WHERE m.name = 'Alex Morgan'
  AND s.class_type_id = (SELECT id FROM class_types WHERE name = 'Yoga')
LIMIT 1;

INSERT INTO bookings
    (member_id, session_id, status, is_confirmed_extra, booked_at)
SELECT m.id, s.id, 'active', FALSE, @now
FROM members m CROSS JOIN class_sessions s
WHERE m.name = 'Priya Shah'
  AND s.class_type_id = (SELECT id FROM class_types WHERE name = 'Yoga')
LIMIT 1;

INSERT INTO bookings
    (member_id, session_id, status, is_confirmed_extra, booked_at)
SELECT m.id, s.id, 'active', FALSE, @now
FROM members m CROSS JOIN class_sessions s
WHERE m.name = 'Diego Torres'
  AND s.class_type_id = (SELECT id FROM class_types WHERE name = 'Yoga')
LIMIT 1;

INSERT INTO bookings
    (member_id, session_id, status, is_confirmed_extra, booked_at)
SELECT m.id, s.id, 'active', TRUE, @now
FROM members m CROSS JOIN class_sessions s
WHERE m.name = 'Taylor Kim'
  AND s.class_type_id = (SELECT id FROM class_types WHERE name = 'Yoga')
LIMIT 1;

INSERT INTO bookings
    (member_id, session_id, status, is_confirmed_extra, booked_at,
     canceled_at, cancellation_source)
SELECT m.id, s.id, 'canceled', FALSE, @now, @now, 'booking'
FROM members m CROSS JOIN class_sessions s
WHERE m.name = 'Taylor Kim'
  AND s.class_type_id = (SELECT id FROM class_types WHERE name = 'Spin')
LIMIT 1;