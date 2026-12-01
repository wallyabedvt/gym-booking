CREATE TABLE IF NOT EXISTS class_types (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT NULL,
    status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_class_types_name (name)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS instructors (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    phone VARCHAR(50) NULL,
    email VARCHAR(254) NULL,
    status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS members (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    phone VARCHAR(50) NULL,
    email VARCHAR(254) NULL,
    status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS class_sessions (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    class_type_id BIGINT UNSIGNED NOT NULL,
    instructor_id BIGINT UNSIGNED NOT NULL,
    start_at DATETIME NOT NULL,
    end_at DATETIME NOT NULL,
    capacity SMALLINT UNSIGNED NOT NULL,
    status ENUM('scheduled', 'canceled') NOT NULL DEFAULT 'scheduled',
    canceled_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT fk_sessions_class_type FOREIGN KEY (class_type_id)
        REFERENCES class_types (id),
    CONSTRAINT fk_sessions_instructor FOREIGN KEY (instructor_id)
        REFERENCES instructors (id),
    CONSTRAINT chk_session_capacity CHECK (capacity >= 1),
    CONSTRAINT chk_session_times CHECK (end_at > start_at),
    INDEX idx_sessions_instructor_time (instructor_id, start_at, end_at),
    INDEX idx_sessions_start (start_at)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS bookings (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    member_id BIGINT UNSIGNED NOT NULL,
    session_id BIGINT UNSIGNED NOT NULL,
    status ENUM('active', 'canceled') NOT NULL DEFAULT 'active',
    is_confirmed_extra BOOLEAN NOT NULL DEFAULT FALSE,
    booked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    canceled_at DATETIME NULL,
    cancellation_source ENUM('booking', 'session') NULL,
    active_unique_key TINYINT
        GENERATED ALWAYS AS (
            CASE WHEN status = 'active' THEN 1 ELSE NULL END
        ) STORED,
    extra_unique_key TINYINT
        GENERATED ALWAYS AS (
            CASE
                WHEN status = 'active' AND is_confirmed_extra = TRUE THEN 1
                ELSE NULL
            END
        ) STORED,
    PRIMARY KEY (id),
    CONSTRAINT fk_bookings_member FOREIGN KEY (member_id)
        REFERENCES members (id),
    CONSTRAINT fk_bookings_session FOREIGN KEY (session_id)
        REFERENCES class_sessions (id),
    CONSTRAINT uq_active_member_session UNIQUE (member_id, session_id, active_unique_key),
    CONSTRAINT uq_active_extra_per_session UNIQUE (session_id, extra_unique_key),
    CONSTRAINT chk_booking_cancelled_history CHECK (
        (status = 'active' AND canceled_at IS NULL AND cancellation_source IS NULL)
        OR
        (status = 'canceled' AND canceled_at IS NOT NULL AND cancellation_source IS NOT NULL)
    ),
    INDEX idx_bookings_session_status (session_id, status)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
