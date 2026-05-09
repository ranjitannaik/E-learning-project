CREATE DATABASE IF NOT EXISTS elearning_db;
USE elearning_db;

-- Drop existing tables to avoid column mismatches from previous attempts
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

-- Create Students Table
CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    bio TEXT,
    joined_date DATE DEFAULT (CURRENT_DATE),
    interests VARCHAR(255)
);

-- Create Courses Table
CREATE TABLE courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL UNIQUE,
    category VARCHAR(255) NOT NULL,
    description TEXT,
    instructor VARCHAR(255) DEFAULT 'Expert Instructor',
    duration VARCHAR(100) DEFAULT '2h 30m',
    thumbnail_url VARCHAR(255),
    video_url VARCHAR(255)
);

-- Create Enrollments Table
CREATE TABLE enrollments (
    student_id INT,
    course_id INT,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'enrolled',
    completed_at TIMESTAMP NULL,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
);

-- Insert some sample courses
INSERT IGNORE INTO courses (title, category, description, video_url) VALUES
('Python for Beginners', 'Programming', 'Learn the basics of Python programming from scratch. Covers variables, loops, functions, and more.', 'https://www.youtube.com/embed/kqtD5dpn9C8'),
('Web Development Bootcamp', 'Web Design', 'Full stack web development course covering HTML, CSS, and basic JavaScript concepts.', 'https://www.youtube.com/embed/nu_pCEXWuAw'),
('Introduction to Data Science', 'Data Science', 'Learn how to analyze data, work with datasets, and visualize information effectively.', 'https://www.youtube.com/embed/ua-CiDNNj30'),
('Mastering UI/UX Design', 'Design', 'Discover the principles of creating beautiful, user-centric interfaces and experiences.', 'https://www.youtube.com/embed/c9Wg6Cb_YlU'),
('React JS Fundamentals', 'Web Design', 'A complete guide to building modern, interactive web applications using React.', 'https://www.youtube.com/embed/Ke90Tje7VS0'),
('Machine Learning Basics', 'Data Science', 'An introduction to AI and building intelligent models to predict outcomes based on data.', 'https://www.youtube.com/embed/Gv9_4yMHFhI');
