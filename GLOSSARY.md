# Gym Class Booking

Shared language for the gym class booking domain. Use these terms consistently when discussing product behavior.

## Class schedule

**Class type**:
A reusable named kind of gym class, with a name and description.
_Avoid_: Class (when referring to a scheduled occurrence)

**Active class type**:
A class type available for new sessions.

**Inactive class type**:
A class type unavailable for new sessions; existing sessions of that type remain bookable.

**Class session**:
One scheduled occurrence of a class type, taught by one instructor at a specific start and end time.
_Avoid_: Class (when referring to a reusable type)

**Capacity**:
The planned number of member spots for one class session; a staff-confirmed over-capacity booking is one additional active booking beyond it.

**Instructor**:
A person assigned to teach a class session.

**Active instructor**:
An instructor available for new session assignments.

**Inactive instructor**:
An instructor unavailable for new assignments; existing sessions may remain associated with them.

## Members and bookings

**Member**:
A person managed by the gym who may be booked into class sessions.

**Active member**:
A member eligible for new bookings.

**Inactive member**:
A member ineligible for new bookings; existing bookings and history remain.

**Booking**:
A member's enrollment in one class session.
_Avoid_: Reservation, registration

**Active booking**:
A booking that has not been canceled and occupies a spot in its class session.

**Canceled booking**:
A retained booking record that no longer occupies a spot and records its cancellation time and source.

**Over-capacity booking**:
The single visibly marked additional active booking allowed for a full class session after staff explicitly confirms the exception.

**Canceled session**:
A class session that will not take place; it remains in the schedule history, and its active bookings are canceled.
