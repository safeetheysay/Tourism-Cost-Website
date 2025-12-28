-- phpMyAdmin SQL Dump
-- version 3.4.5
-- http://www.phpmyadmin.net
--
-- Host: localhost
-- Generation Time: Dec 28, 2025 at 08:31 PM
-- Server version: 5.5.16
-- PHP Version: 5.3.8

SET SQL_MODE="NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;

--
-- Database: `tourism_site`
--

-- --------------------------------------------------------

--
-- Table structure for table `packages`
--

CREATE TABLE IF NOT EXISTS `packages` (
  `package_id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `destination` varchar(100) NOT NULL,
  `country` varchar(50) NOT NULL,
  `description` text,
  `package_tier` enum('budget','midrange','luxury') NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `duration_days` int(11) DEFAULT '7',
  `best_time` varchar(200) DEFAULT NULL,
  `weather` varchar(100) DEFAULT NULL,
  `inclusions` text,
  `exclusions` text,
  `image` varchar(500) DEFAULT NULL,
  `is_featured` tinyint(1) DEFAULT '0',
  `is_active` tinyint(1) DEFAULT '1',
  `updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`package_id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=3 ;

--
-- Dumping data for table `packages`
--

INSERT INTO `packages` (`package_id`, `title`, `destination`, `country`, `description`, `package_tier`, `price`, `duration_days`, `best_time`, `weather`, `inclusions`, `exclusions`, `image`, `is_featured`, `is_active`, `updated_at`) VALUES
(1, 'Murree Hills Getaway', 'Murree', 'Pakistan', 'Enjoy a peaceful trip to Murree with mountain views, cool weather, and scenic chairlifts.', 'midrange', '45000.00', 3, 'March to September', 'Cool & Pleasant', 'Hotel stay, breakfast, transport, sightseeing', 'Lunch, dinner, personal expenses', 'murree.jpg', 1, 1, '2025-12-28 22:40:14'),
(2, 'Murree Hills Getaway', 'Murree', 'Pakistan', 'Enjoy a peaceful trip to Murree with mountain views, cool weather, and scenic chairlifts.', 'midrange', '45000.00', 3, 'March to September', 'Cool & Pleasant', 'Hotel stay, breakfast, transport, sightseeing', 'Lunch, dinner, personal expenses', 'murree.jpg', 1, 1, '2025-12-28 22:40:36');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE IF NOT EXISTS `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('user','admin') NOT NULL DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=2 ;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `role`, `created_at`) VALUES
(1, 'admin', 'admin', 'admin', '2025-12-28 14:07:04');

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
