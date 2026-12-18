-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: smart_attendance_db
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `smart_attendance_db`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `smart_attendance_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `smart_attendance_db`;

--
-- Table structure for table `academics_academicyear`
--

DROP TABLE IF EXISTS `academics_academicyear`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_academicyear` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(20) NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `is_current` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_academicyear`
--

LOCK TABLES `academics_academicyear` WRITE;
/*!40000 ALTER TABLE `academics_academicyear` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_academicyear` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_classsession`
--

DROP TABLE IF EXISTS `academics_classsession`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_classsession` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `venue` varchar(100) NOT NULL,
  `date` date NOT NULL,
  `start_time` time(6) NOT NULL,
  `end_time` time(6) NOT NULL,
  `status` varchar(20) NOT NULL,
  `notes` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `academic_year_id` bigint(20) NOT NULL,
  `lecturer_id` bigint(20) NOT NULL,
  `course_id` bigint(20) NOT NULL,
  `semester_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `academics_classsessi_academic_year_id_9d84cd48_fk_academics` (`academic_year_id`),
  KEY `academics_classsessi_lecturer_id_1da8504a_fk_lecturers` (`lecturer_id`),
  KEY `academics_classsessi_semester_id_7a4eb5e6_fk_academics` (`semester_id`),
  KEY `academics_c_date_2b4bc4_idx` (`date`,`lecturer_id`),
  KEY `academics_c_course__def1a1_idx` (`course_id`,`date`),
  CONSTRAINT `academics_classsessi_academic_year_id_9d84cd48_fk_academics` FOREIGN KEY (`academic_year_id`) REFERENCES `academics_academicyear` (`id`),
  CONSTRAINT `academics_classsessi_lecturer_id_1da8504a_fk_lecturers` FOREIGN KEY (`lecturer_id`) REFERENCES `lecturers_lecturer` (`id`),
  CONSTRAINT `academics_classsessi_semester_id_7a4eb5e6_fk_academics` FOREIGN KEY (`semester_id`) REFERENCES `academics_semester` (`id`),
  CONSTRAINT `academics_classsession_course_id_13248264_fk_academics_course_id` FOREIGN KEY (`course_id`) REFERENCES `academics_course` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_classsession`
--

LOCK TABLES `academics_classsession` WRITE;
/*!40000 ALTER TABLE `academics_classsession` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_classsession` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_course`
--

DROP TABLE IF EXISTS `academics_course`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_course` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `title` varchar(200) NOT NULL,
  `credit_hours` int(10) unsigned NOT NULL CHECK (`credit_hours` >= 0),
  `description` longtext NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `department_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `academics_course_department_id_afe8fcd1_fk_academics` (`department_id`),
  CONSTRAINT `academics_course_department_id_afe8fcd1_fk_academics` FOREIGN KEY (`department_id`) REFERENCES `academics_department` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_course`
--

LOCK TABLES `academics_course` WRITE;
/*!40000 ALTER TABLE `academics_course` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_course` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_courseassignment`
--

DROP TABLE IF EXISTS `academics_courseassignment`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_courseassignment` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `assigned_at` datetime(6) NOT NULL,
  `academic_year_id` bigint(20) NOT NULL,
  `course_id` bigint(20) NOT NULL,
  `lecturer_id` bigint(20) NOT NULL,
  `semester_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `academics_courseassignme_lecturer_id_course_id_se_fcc1048d_uniq` (`lecturer_id`,`course_id`,`semester_id`,`academic_year_id`),
  KEY `academics_courseassi_academic_year_id_1fa77b41_fk_academics` (`academic_year_id`),
  KEY `academics_courseassi_course_id_9112ed89_fk_academics` (`course_id`),
  KEY `academics_courseassi_semester_id_fe801eae_fk_academics` (`semester_id`),
  CONSTRAINT `academics_courseassi_academic_year_id_1fa77b41_fk_academics` FOREIGN KEY (`academic_year_id`) REFERENCES `academics_academicyear` (`id`),
  CONSTRAINT `academics_courseassi_course_id_9112ed89_fk_academics` FOREIGN KEY (`course_id`) REFERENCES `academics_course` (`id`),
  CONSTRAINT `academics_courseassi_lecturer_id_b668aa5e_fk_lecturers` FOREIGN KEY (`lecturer_id`) REFERENCES `lecturers_lecturer` (`id`),
  CONSTRAINT `academics_courseassi_semester_id_fe801eae_fk_academics` FOREIGN KEY (`semester_id`) REFERENCES `academics_semester` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_courseassignment`
--

LOCK TABLES `academics_courseassignment` WRITE;
/*!40000 ALTER TABLE `academics_courseassignment` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_courseassignment` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_department`
--

DROP TABLE IF EXISTS `academics_department`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_department` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  `code` varchar(20) NOT NULL,
  `description` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_department`
--

LOCK TABLES `academics_department` WRITE;
/*!40000 ALTER TABLE `academics_department` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_department` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_programme`
--

DROP TABLE IF EXISTS `academics_programme`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_programme` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  `code` varchar(20) NOT NULL,
  `description` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `department_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  UNIQUE KEY `academics_programme_name_department_id_c9973404_uniq` (`name`,`department_id`),
  KEY `academics_programme_department_id_a475ba73_fk_academics` (`department_id`),
  CONSTRAINT `academics_programme_department_id_a475ba73_fk_academics` FOREIGN KEY (`department_id`) REFERENCES `academics_department` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_programme`
--

LOCK TABLES `academics_programme` WRITE;
/*!40000 ALTER TABLE `academics_programme` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_programme` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_semester`
--

DROP TABLE IF EXISTS `academics_semester`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_semester` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(10) NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `is_current` tinyint(1) NOT NULL,
  `academic_year_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `academics_semester_academic_year_id_name_9c1130ae_uniq` (`academic_year_id`,`name`),
  CONSTRAINT `academics_semester_academic_year_id_0880b6fb_fk_academics` FOREIGN KEY (`academic_year_id`) REFERENCES `academics_academicyear` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_semester`
--

LOCK TABLES `academics_semester` WRITE;
/*!40000 ALTER TABLE `academics_semester` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_semester` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `academics_studentcourse`
--

DROP TABLE IF EXISTS `academics_studentcourse`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `academics_studentcourse` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `registered_at` datetime(6) NOT NULL,
  `academic_year_id` bigint(20) NOT NULL,
  `course_id` bigint(20) NOT NULL,
  `semester_id` bigint(20) NOT NULL,
  `student_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `academics_studentcourse_student_id_course_id_sem_c6b6b36e_uniq` (`student_id`,`course_id`,`semester_id`,`academic_year_id`),
  KEY `academics_studentcou_academic_year_id_d2ffd22f_fk_academics` (`academic_year_id`),
  KEY `academics_studentcou_course_id_7d0a7059_fk_academics` (`course_id`),
  KEY `academics_studentcou_semester_id_203ed884_fk_academics` (`semester_id`),
  CONSTRAINT `academics_studentcou_academic_year_id_d2ffd22f_fk_academics` FOREIGN KEY (`academic_year_id`) REFERENCES `academics_academicyear` (`id`),
  CONSTRAINT `academics_studentcou_course_id_7d0a7059_fk_academics` FOREIGN KEY (`course_id`) REFERENCES `academics_course` (`id`),
  CONSTRAINT `academics_studentcou_semester_id_203ed884_fk_academics` FOREIGN KEY (`semester_id`) REFERENCES `academics_semester` (`id`),
  CONSTRAINT `academics_studentcou_student_id_30675141_fk_students_` FOREIGN KEY (`student_id`) REFERENCES `students_student` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `academics_studentcourse`
--

LOCK TABLES `academics_studentcourse` WRITE;
/*!40000 ALTER TABLE `academics_studentcourse` DISABLE KEYS */;
/*!40000 ALTER TABLE `academics_studentcourse` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `accounts_auditlog`
--

DROP TABLE IF EXISTS `accounts_auditlog`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `accounts_auditlog` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `action` varchar(20) NOT NULL,
  `model_name` varchar(100) NOT NULL,
  `object_id` varchar(100) NOT NULL,
  `description` longtext NOT NULL,
  `ip_address` char(39) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `actor_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `accounts_auditlog_actor_id_f3348b18_fk_accounts_user_id` (`actor_id`),
  CONSTRAINT `accounts_auditlog_actor_id_f3348b18_fk_accounts_user_id` FOREIGN KEY (`actor_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `accounts_auditlog`
--

LOCK TABLES `accounts_auditlog` WRITE;
/*!40000 ALTER TABLE `accounts_auditlog` DISABLE KEYS */;
/*!40000 ALTER TABLE `accounts_auditlog` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `accounts_systemsetting`
--

DROP TABLE IF EXISTS `accounts_systemsetting`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `accounts_systemsetting` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `satisfactory_min` int(10) unsigned NOT NULL CHECK (`satisfactory_min` >= 0),
  `warning_min` int(10) unsigned NOT NULL CHECK (`warning_min` >= 0),
  `updated_at` datetime(6) NOT NULL,
  `university_name` varchar(200) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `accounts_systemsetting`
--

LOCK TABLES `accounts_systemsetting` WRITE;
/*!40000 ALTER TABLE `accounts_systemsetting` DISABLE KEYS */;
INSERT INTO `accounts_systemsetting` VALUES (1,75,60,'2026-12-18 18:06:44.254292','Smart Student Attendance System');
/*!40000 ALTER TABLE `accounts_systemsetting` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `accounts_user`
--

DROP TABLE IF EXISTS `accounts_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `accounts_user` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `role` varchar(20) NOT NULL,
  `phone_number` varchar(30) NOT NULL,
  `must_change_password` tinyint(1) NOT NULL,
  `is_active_account` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `accounts_user`
--

LOCK TABLES `accounts_user` WRITE;
/*!40000 ALTER TABLE `accounts_user` DISABLE KEYS */;
INSERT INTO `accounts_user` VALUES (1,'pbkdf2_sha256$1000000$SXCBCnZvXHihExcHRbgojJ$r2ZSIZks3t+pPBOyGWQB2JQOKViYgYU52B/5aOBVnM8=',NULL,1,'admin','System','Administrator','admin@example.com',1,1,'2026-12-18 18:06:41.863209','ADMIN','',0,1);
/*!40000 ALTER TABLE `accounts_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `accounts_user_groups`
--

DROP TABLE IF EXISTS `accounts_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `accounts_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `accounts_user_groups_user_id_group_id_59c0b32f_uniq` (`user_id`,`group_id`),
  KEY `accounts_user_groups_group_id_bd11a704_fk_auth_group_id` (`group_id`),
  CONSTRAINT `accounts_user_groups_group_id_bd11a704_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `accounts_user_groups_user_id_52b62117_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `accounts_user_groups`
--

LOCK TABLES `accounts_user_groups` WRITE;
/*!40000 ALTER TABLE `accounts_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `accounts_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `accounts_user_user_permissions`
--

DROP TABLE IF EXISTS `accounts_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `accounts_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `accounts_user_user_permi_user_id_permission_id_2ab516c2_uniq` (`user_id`,`permission_id`),
  KEY `accounts_user_user_p_permission_id_113bb443_fk_auth_perm` (`permission_id`),
  CONSTRAINT `accounts_user_user_p_permission_id_113bb443_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `accounts_user_user_p_user_id_e4f0a161_fk_accounts_` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `accounts_user_user_permissions`
--

LOCK TABLES `accounts_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `accounts_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `accounts_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `attendance_attendancerecord`
--

DROP TABLE IF EXISTS `attendance_attendancerecord`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `attendance_attendancerecord` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `status` varchar(10) NOT NULL,
  `arrival_time` time(6) DEFAULT NULL,
  `departure_time` time(6) DEFAULT NULL,
  `remarks` varchar(255) NOT NULL,
  `is_submitted` tinyint(1) NOT NULL,
  `submitted_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `class_session_id` bigint(20) NOT NULL,
  `recorded_by_id` bigint(20) DEFAULT NULL,
  `student_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `attendance_attendancerec_class_session_id_student_31246aa4_uniq` (`class_session_id`,`student_id`),
  KEY `attendance_attendanc_recorded_by_id_3f6a7f94_fk_accounts_` (`recorded_by_id`),
  KEY `attendance__class_s_9f8af7_idx` (`class_session_id`,`status`),
  KEY `attendance__student_fb4d40_idx` (`student_id`,`status`),
  CONSTRAINT `attendance_attendanc_class_session_id_84228187_fk_academics` FOREIGN KEY (`class_session_id`) REFERENCES `academics_classsession` (`id`),
  CONSTRAINT `attendance_attendanc_recorded_by_id_3f6a7f94_fk_accounts_` FOREIGN KEY (`recorded_by_id`) REFERENCES `accounts_user` (`id`),
  CONSTRAINT `attendance_attendanc_student_id_d242c468_fk_students_` FOREIGN KEY (`student_id`) REFERENCES `students_student` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `attendance_attendancerecord`
--

LOCK TABLES `attendance_attendancerecord` WRITE;
/*!40000 ALTER TABLE `attendance_attendancerecord` DISABLE KEYS */;
/*!40000 ALTER TABLE `attendance_attendancerecord` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=85 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add content type',4,'add_contenttype'),(14,'Can change content type',4,'change_contenttype'),(15,'Can delete content type',4,'delete_contenttype'),(16,'Can view content type',4,'view_contenttype'),(17,'Can add session',5,'add_session'),(18,'Can change session',5,'change_session'),(19,'Can delete session',5,'delete_session'),(20,'Can view session',5,'view_session'),(21,'Can add System setting',6,'add_systemsetting'),(22,'Can change System setting',6,'change_systemsetting'),(23,'Can delete System setting',6,'delete_systemsetting'),(24,'Can view System setting',6,'view_systemsetting'),(25,'Can add user',7,'add_user'),(26,'Can change user',7,'change_user'),(27,'Can delete user',7,'delete_user'),(28,'Can view user',7,'view_user'),(29,'Can add audit log',8,'add_auditlog'),(30,'Can change audit log',8,'change_auditlog'),(31,'Can delete audit log',8,'delete_auditlog'),(32,'Can view audit log',8,'view_auditlog'),(33,'Can add academic year',9,'add_academicyear'),(34,'Can change academic year',9,'change_academicyear'),(35,'Can delete academic year',9,'delete_academicyear'),(36,'Can view academic year',9,'view_academicyear'),(37,'Can add course',10,'add_course'),(38,'Can change course',10,'change_course'),(39,'Can delete course',10,'delete_course'),(40,'Can view course',10,'view_course'),(41,'Can add course assignment',11,'add_courseassignment'),(42,'Can change course assignment',11,'change_courseassignment'),(43,'Can delete course assignment',11,'delete_courseassignment'),(44,'Can view course assignment',11,'view_courseassignment'),(45,'Can add department',12,'add_department'),(46,'Can change department',12,'change_department'),(47,'Can delete department',12,'delete_department'),(48,'Can view department',12,'view_department'),(49,'Can add programme',13,'add_programme'),(50,'Can change programme',13,'change_programme'),(51,'Can delete programme',13,'delete_programme'),(52,'Can view programme',13,'view_programme'),(53,'Can add semester',14,'add_semester'),(54,'Can change semester',14,'change_semester'),(55,'Can delete semester',14,'delete_semester'),(56,'Can view semester',14,'view_semester'),(57,'Can add student course',15,'add_studentcourse'),(58,'Can change student course',15,'change_studentcourse'),(59,'Can delete student course',15,'delete_studentcourse'),(60,'Can view student course',15,'view_studentcourse'),(61,'Can add class session',16,'add_classsession'),(62,'Can change class session',16,'change_classsession'),(63,'Can delete class session',16,'delete_classsession'),(64,'Can view class session',16,'view_classsession'),(65,'Can add student',17,'add_student'),(66,'Can change student',17,'change_student'),(67,'Can delete student',17,'delete_student'),(68,'Can view student',17,'view_student'),(69,'Can add lecturer',18,'add_lecturer'),(70,'Can change lecturer',18,'change_lecturer'),(71,'Can delete lecturer',18,'delete_lecturer'),(72,'Can view lecturer',18,'view_lecturer'),(73,'Can add attendance record',19,'add_attendancerecord'),(74,'Can change attendance record',19,'change_attendancerecord'),(75,'Can delete attendance record',19,'delete_attendancerecord'),(76,'Can view attendance record',19,'view_attendancerecord'),(77,'Can add notification',20,'add_notification'),(78,'Can change notification',20,'change_notification'),(79,'Can delete notification',20,'delete_notification'),(80,'Can view notification',20,'view_notification'),(81,'Can add Facial template',21,'add_facialtemplate'),(82,'Can change Facial template',21,'change_facialtemplate'),(83,'Can delete Facial template',21,'delete_facialtemplate'),(84,'Can view Facial template',21,'view_facialtemplate');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_accounts_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (9,'academics','academicyear'),(16,'academics','classsession'),(10,'academics','course'),(11,'academics','courseassignment'),(12,'academics','department'),(13,'academics','programme'),(14,'academics','semester'),(15,'academics','studentcourse'),(8,'accounts','auditlog'),(6,'accounts','systemsetting'),(7,'accounts','user'),(1,'admin','logentry'),(19,'attendance','attendancerecord'),(3,'auth','group'),(2,'auth','permission'),(4,'contenttypes','contenttype'),(21,'facial_recognition','facialtemplate'),(18,'lecturers','lecturer'),(20,'notifications','notification'),(5,'sessions','session'),(17,'students','student');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-12-18 18:06:03.919378'),(2,'contenttypes','0002_remove_content_type_name','2026-12-18 18:06:04.032086'),(3,'auth','0001_initial','2026-12-18 18:06:04.369986'),(4,'auth','0002_alter_permission_name_max_length','2026-12-18 18:06:04.454456'),(5,'auth','0003_alter_user_email_max_length','2026-12-18 18:06:04.466987'),(6,'auth','0004_alter_user_username_opts','2026-12-18 18:06:04.480834'),(7,'auth','0005_alter_user_last_login_null','2026-12-18 18:06:04.494982'),(8,'auth','0006_require_contenttypes_0002','2026-12-18 18:06:04.497560'),(9,'auth','0007_alter_validators_add_error_messages','2026-12-18 18:06:04.506626'),(10,'auth','0008_alter_user_username_max_length','2026-12-18 18:06:04.517517'),(11,'auth','0009_alter_user_last_name_max_length','2026-12-18 18:06:04.541406'),(12,'auth','0010_alter_group_name_max_length','2026-12-18 18:06:04.558023'),(13,'auth','0011_update_proxy_permissions','2026-12-18 18:06:04.567455'),(14,'auth','0012_alter_user_first_name_max_length','2026-12-18 18:06:04.575595'),(15,'accounts','0001_initial','2026-12-18 18:06:05.001908'),(16,'academics','0001_initial','2026-12-18 18:06:05.349354'),(17,'students','0001_initial','2026-12-18 18:06:05.631164'),(18,'lecturers','0001_initial','2026-12-18 18:06:05.876555'),(19,'academics','0002_initial','2026-12-18 18:06:07.782824'),(20,'accounts','0002_systemsetting_university_name','2026-12-18 18:06:07.820833'),(21,'admin','0001_initial','2026-12-18 18:06:08.017647'),(22,'admin','0002_logentry_remove_auto_add','2026-12-18 18:06:08.048284'),(23,'admin','0003_logentry_add_action_flag_choices','2026-12-18 18:06:08.075455'),(24,'attendance','0001_initial','2026-12-18 18:06:08.533893'),(25,'facial_recognition','0001_initial','2026-12-18 18:06:08.801099'),(26,'facial_recognition','0002_alter_facialtemplate_options_and_more','2026-12-18 18:06:08.989443'),(27,'notifications','0001_initial','2026-12-18 18:06:09.113595'),(28,'sessions','0001_initial','2026-12-18 18:06:09.166405');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `facial_recognition_facialtemplate`
--

DROP TABLE IF EXISTS `facial_recognition_facialtemplate`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `facial_recognition_facialtemplate` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `encoding` longblob DEFAULT NULL,
  `image` varchar(100) DEFAULT NULL,
  `consent_given` tinyint(1) NOT NULL,
  `consent_date` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `student_id` bigint(20) NOT NULL,
  `consent_withdrawn_at` datetime(6) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `student_id` (`student_id`),
  CONSTRAINT `facial_recognition_f_student_id_eb5e1d84_fk_students_` FOREIGN KEY (`student_id`) REFERENCES `students_student` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `facial_recognition_facialtemplate`
--

LOCK TABLES `facial_recognition_facialtemplate` WRITE;
/*!40000 ALTER TABLE `facial_recognition_facialtemplate` DISABLE KEYS */;
/*!40000 ALTER TABLE `facial_recognition_facialtemplate` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `lecturers_lecturer`
--

DROP TABLE IF EXISTS `lecturers_lecturer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `lecturers_lecturer` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `staff_id` varchar(20) NOT NULL,
  `phone_number` varchar(30) NOT NULL,
  `office_location` varchar(100) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `department_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `staff_id` (`staff_id`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `lecturers_lecturer_department_id_36ff6760_fk_academics` (`department_id`),
  CONSTRAINT `lecturers_lecturer_department_id_36ff6760_fk_academics` FOREIGN KEY (`department_id`) REFERENCES `academics_department` (`id`),
  CONSTRAINT `lecturers_lecturer_user_id_16038e15_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `lecturers_lecturer`
--

LOCK TABLES `lecturers_lecturer` WRITE;
/*!40000 ALTER TABLE `lecturers_lecturer` DISABLE KEYS */;
/*!40000 ALTER TABLE `lecturers_lecturer` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications_notification`
--

DROP TABLE IF EXISTS `notifications_notification`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `notifications_notification` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `message` longtext NOT NULL,
  `notification_type` varchar(20) NOT NULL,
  `is_read` tinyint(1) NOT NULL,
  `link` varchar(255) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `recipient_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `notifications_notifi_recipient_id_d055f3f0_fk_accounts_` (`recipient_id`),
  CONSTRAINT `notifications_notifi_recipient_id_d055f3f0_fk_accounts_` FOREIGN KEY (`recipient_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications_notification`
--

LOCK TABLES `notifications_notification` WRITE;
/*!40000 ALTER TABLE `notifications_notification` DISABLE KEYS */;
/*!40000 ALTER TABLE `notifications_notification` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `students_student`
--

DROP TABLE IF EXISTS `students_student`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `students_student` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `student_id` varchar(20) NOT NULL,
  `registration_number` varchar(50) NOT NULL,
  `year_of_study` smallint(5) unsigned NOT NULL CHECK (`year_of_study` >= 0),
  `phone_number` varchar(30) NOT NULL,
  `photo` varchar(100) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `department_id` bigint(20) NOT NULL,
  `programme_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `student_id` (`student_id`),
  UNIQUE KEY `registration_number` (`registration_number`),
  UNIQUE KEY `user_id` (`user_id`),
  KEY `students_student_department_id_3d05e923_fk_academics` (`department_id`),
  KEY `students_student_programme_id_40435427_fk_academics_programme_id` (`programme_id`),
  CONSTRAINT `students_student_department_id_3d05e923_fk_academics` FOREIGN KEY (`department_id`) REFERENCES `academics_department` (`id`),
  CONSTRAINT `students_student_programme_id_40435427_fk_academics_programme_id` FOREIGN KEY (`programme_id`) REFERENCES `academics_programme` (`id`),
  CONSTRAINT `students_student_user_id_56286dbb_fk_accounts_user_id` FOREIGN KEY (`user_id`) REFERENCES `accounts_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `students_student`
--

LOCK TABLES `students_student` WRITE;
/*!40000 ALTER TABLE `students_student` DISABLE KEYS */;
/*!40000 ALTER TABLE `students_student` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'smart_attendance_db'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-18 21:11:18
