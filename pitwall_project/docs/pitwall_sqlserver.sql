IF DB_ID(N'Pitwall') IS NULL CREATE DATABASE Pitwall;
GO
USE Pitwall;
GO

CREATE TABLE users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    full_name NVARCHAR(100) NOT NULL,
    email NVARCHAR(160) NOT NULL UNIQUE,
    password_hash NVARCHAR(255) NOT NULL,
    role NVARCHAR(10) NOT NULL DEFAULT 'fan' CHECK (role IN ('admin','fan')),
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
GO
CREATE TABLE teams (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE,
    country NVARCHAR(100) NOT NULL,
    color NVARCHAR(20) NOT NULL DEFAULT '#b7ff2a'
);
GO
CREATE TABLE drivers (
    id INT IDENTITY(1,1) PRIMARY KEY,
    first_name NVARCHAR(100) NOT NULL,
    last_name NVARCHAR(100) NOT NULL,
    code NVARCHAR(10) NOT NULL UNIQUE,
    nationality NVARCHAR(100) NOT NULL DEFAULT '',
    car_number INT NOT NULL UNIQUE,
    team_id INT NULL REFERENCES teams(id) ON DELETE SET NULL
);
GO
CREATE TABLE circuits (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(150) NOT NULL UNIQUE,
    country NVARCHAR(100) NOT NULL,
    city NVARCHAR(100) NOT NULL DEFAULT '',
    length_km DECIMAL(6,3) NOT NULL DEFAULT 0,
    laps INT NOT NULL DEFAULT 0
);
GO
CREATE TABLE races (
    id INT IDENTITY(1,1) PRIMARY KEY,
    round_no INT NOT NULL UNIQUE,
    name NVARCHAR(150) NOT NULL,
    race_date DATE NOT NULL,
    circuit_id INT NULL REFERENCES circuits(id) ON DELETE SET NULL,
    status NVARCHAR(10) NOT NULL DEFAULT 'upcoming' CHECK (status IN ('upcoming','completed','cancelled'))
);
GO
CREATE TABLE tickets (
    id INT IDENTITY(1,1) PRIMARY KEY,
    race_id INT NOT NULL REFERENCES races(id) ON DELETE CASCADE,
    category NVARCHAR(50) NOT NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price>=0),
    capacity INT NOT NULL CHECK (capacity>=0),
    UNIQUE (race_id,category)
);
GO
CREATE TABLE bookings (
    id INT IDENTITY(1,1) PRIMARY KEY,
    booking_code NVARCHAR(30) NOT NULL UNIQUE,
    fan_id INT NOT NULL REFERENCES users(id),
    ticket_id INT NOT NULL REFERENCES tickets(id),
    quantity INT NOT NULL CHECK (quantity>0),
    status NVARCHAR(10) NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed','cancelled')),
    payment_status NVARCHAR(10) NOT NULL DEFAULT 'unpaid' CHECK (payment_status IN ('unpaid','paid')),
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);
GO
CREATE TABLE results (
    id INT IDENTITY(1,1) PRIMARY KEY,
    race_id INT NOT NULL REFERENCES races(id) ON DELETE CASCADE,
    driver_id INT NOT NULL REFERENCES drivers(id) ON DELETE CASCADE,
    position INT NULL CHECK (position BETWEEN 1 AND 30),
    status NVARCHAR(10) NOT NULL DEFAULT 'Finished' CHECK (status IN ('Finished','DNF')),
    points INT NOT NULL DEFAULT 0,
    UNIQUE (race_id,driver_id)
);
GO
CREATE UNIQUE INDEX ux_results_position ON results(race_id, position) WHERE position IS NOT NULL;
GO

SET IDENTITY_INSERT users ON;
INSERT INTO users (id,full_name,email,password_hash,role,created_at) VALUES (1,N'Pitwall Administrator',N'admin@pitwall.local',N'c2d1353f2beb1c605bd2cdee9d4869fc$79ff8a07dc4fb2c25817bb438e2e2e3266c9a759b0b5b4ba21d61035e0cbe82e',N'admin',N'2026-12-23 22:38:21');
INSERT INTO users (id,full_name,email,password_hash,role,created_at) VALUES (2,N'Demo Fan',N'fan@pitwall.com',N'f85025d79e1ce0ad42e31f86fcfe9694$3e29d0d3498c043b460dde7331407d56d3c4e32219c368fe4ec33999a6513877',N'fan',N'2026-12-23 22:38:21');
SET IDENTITY_INSERT users OFF;
GO

SET IDENTITY_INSERT teams ON;
INSERT INTO teams (id,name,country,color) VALUES (1,N'Mercedes',N'Germany',N'#27F4D2');
INSERT INTO teams (id,name,country,color) VALUES (2,N'Red Bull Racing',N'Austria',N'#3671C6');
INSERT INTO teams (id,name,country,color) VALUES (3,N'Ferrari',N'Italy',N'#E80020');
INSERT INTO teams (id,name,country,color) VALUES (4,N'McLaren',N'United Kingdom',N'#FF8700');
INSERT INTO teams (id,name,country,color) VALUES (5,N'Racing Bulls',N'Italy',N'#6692FF');
INSERT INTO teams (id,name,country,color) VALUES (6,N'Alpine',N'France',N'#2293D1');
INSERT INTO teams (id,name,country,color) VALUES (7,N'Haas F1 Team',N'United States',N'#B6BABD');
INSERT INTO teams (id,name,country,color) VALUES (8,N'Audi',N'Germany',N'#F50537');
INSERT INTO teams (id,name,country,color) VALUES (9,N'Williams',N'United Kingdom',N'#64C4FF');
INSERT INTO teams (id,name,country,color) VALUES (10,N'Aston Martin',N'United Kingdom',N'#229971');
INSERT INTO teams (id,name,country,color) VALUES (11,N'Cadillac',N'United States',N'#D0D0D0');
SET IDENTITY_INSERT teams OFF;
GO

SET IDENTITY_INSERT drivers ON;
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (1,N'Max',N'Verstappen',N'VER',N'Dutch',3,2);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (2,N'Kimi',N'Antonelli',N'ANT',N'Italian',12,1);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (3,N'George',N'Russell',N'RUS',N'British',63,1);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (4,N'Lando',N'Norris',N'NOR',N'British',1,4);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (5,N'Lewis',N'Hamilton',N'HAM',N'British',44,3);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (6,N'Charles',N'Leclerc',N'LEC',N'Monegasque',16,3);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (7,N'Oscar',N'Piastri',N'PIA',N'Australian',81,4);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (8,N'Isack',N'Hadjar',N'HAD',N'French',6,2);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (9,N'Liam',N'Lawson',N'LAW',N'New Zealander',30,5);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (10,N'Pierre',N'Gasly',N'GAS',N'French',10,6);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (11,N'Arvid',N'Lindblad',N'LIN',N'British',41,5);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (12,N'Franco',N'Colapinto',N'COL',N'Argentine',43,6);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (13,N'Oliver',N'Bearman',N'BEA',N'British',87,7);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (14,N'Gabriel',N'Bortoleto',N'BOR',N'Brazilian',5,8);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (15,N'Nico',N'Hulkenberg',N'HUL',N'German',27,8);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (16,N'Carlos',N'Sainz',N'SAI',N'Spanish',55,9);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (17,N'Fernando',N'Alonso',N'ALO',N'Spanish',14,10);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (18,N'Esteban',N'Ocon',N'OCO',N'French',31,7);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (19,N'Alexander',N'Albon',N'ALB',N'Thai',23,9);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (20,N'Ryo',N'Hirakawa',N'HIR',N'Japanese',50,7);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (21,N'Yuki',N'Tsunoda',N'TSU',N'Japanese',22,5);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (22,N'Valtteri',N'Bottas',N'BOT',N'Finnish',77,11);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (23,N'Rafael',N'Camara',N'CAM',N'Brazilian',62,7);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (24,N'Lance',N'Stroll',N'STR',N'Canadian',18,10);
INSERT INTO drivers (id,first_name,last_name,code,nationality,car_number,team_id) VALUES (25,N'Sergio',N'Perez',N'PER',N'Mexican',11,11);
SET IDENTITY_INSERT drivers OFF;
GO

SET IDENTITY_INSERT circuits ON;
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (1,N'Albert Park Circuit',N'Australia',N'Melbourne',5.278,58);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (2,N'Shanghai International Circuit',N'China',N'Shanghai',5.451,56);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (3,N'Suzuka Circuit',N'Japan',N'Suzuka',5.807,53);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (4,N'Bahrain International Circuit',N'Bahrain',N'Sakhir',5.412,57);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (5,N'Jeddah Corniche Circuit',N'Saudi Arabia',N'Jeddah',6.174,50);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (6,N'Miami International Autodrome',N'United States',N'Miami',5.412,57);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (7,N'Autodromo Enzo e Dino Ferrari',N'Italy',N'Imola',4.909,63);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (8,N'Circuit de Monaco',N'Monaco',N'Monte Carlo',3.337,78);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (9,N'Circuit de Barcelona-Catalunya',N'Spain',N'Barcelona',4.657,66);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (10,N'Circuit Gilles-Villeneuve',N'Canada',N'Montreal',4.361,70);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (11,N'Red Bull Ring',N'Austria',N'Spielberg',4.318,71);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (12,N'Silverstone Circuit',N'United Kingdom',N'Silverstone',5.891,52);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (13,N'Circuit de Spa-Francorchamps',N'Belgium',N'Spa-Francorchamps',7.004,44);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (14,N'Hungaroring',N'Hungary',N'Budapest',4.381,70);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (15,N'Circuit Zandvoort',N'Netherlands',N'Zandvoort',4.259,72);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (16,N'Autodromo Nazionale Monza',N'Italy',N'Monza',5.793,53);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (17,N'Baku City Circuit',N'Azerbaijan',N'Baku',6.003,51);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (18,N'Marina Bay Street Circuit',N'Singapore',N'Singapore',4.94,62);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (19,N'Circuit of The Americas',N'United States',N'Austin',5.513,56);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (20,N'Autódromo Hermanos Rodríguez',N'Mexico',N'Mexico City',4.304,71);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (21,N'Interlagos Circuit',N'Brazil',N'São Paulo',4.309,71);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (22,N'Las Vegas Strip Circuit',N'United States',N'Las Vegas',6.201,50);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (23,N'Lusail International Circuit',N'Qatar',N'Lusail',5.419,57);
INSERT INTO circuits (id,name,country,city,length_km,laps) VALUES (24,N'Yas Marina Circuit',N'United Arab Emirates',N'Abu Dhabi',5.281,58);
SET IDENTITY_INSERT circuits OFF;
GO

SET IDENTITY_INSERT races ON;
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (1,1,N'Australian Grand Prix',N'2027-03-07',1,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (2,2,N'Chinese Grand Prix',N'2027-03-14',2,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (3,3,N'Japanese Grand Prix',N'2027-03-28',3,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (4,4,N'Bahrain Grand Prix',N'2027-04-11',4,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (5,5,N'Saudi Arabian Grand Prix',N'2027-04-18',5,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (6,6,N'Miami Grand Prix',N'2027-05-02',6,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (7,7,N'Emilia-Romagna Grand Prix',N'2027-05-16',7,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (8,8,N'Monaco Grand Prix',N'2027-05-23',8,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (9,9,N'Spanish Grand Prix',N'2027-05-30',9,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (10,10,N'Canadian Grand Prix',N'2027-06-13',10,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (11,11,N'Austrian Grand Prix',N'2027-06-27',11,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (12,12,N'British Grand Prix',N'2027-07-04',12,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (13,13,N'Belgian Grand Prix',N'2027-07-18',13,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (14,14,N'Hungarian Grand Prix',N'2027-08-01',14,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (15,15,N'Dutch Grand Prix',N'2027-08-29',15,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (16,16,N'Italian Grand Prix',N'2027-09-05',16,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (17,17,N'Azerbaijan Grand Prix',N'2027-09-19',17,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (18,18,N'Singapore Grand Prix',N'2027-10-03',18,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (19,19,N'United States Grand Prix',N'2027-10-17',19,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (20,20,N'Mexico City Grand Prix',N'2027-10-24',20,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (21,21,N'São Paulo Grand Prix',N'2027-11-07',21,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (22,22,N'Las Vegas Grand Prix',N'2027-11-20',22,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (23,23,N'Qatar Grand Prix',N'2027-11-28',23,N'upcoming');
INSERT INTO races (id,round_no,name,race_date,circuit_id,status) VALUES (24,24,N'Abu Dhabi Grand Prix',N'2027-12-05',24,N'upcoming');
SET IDENTITY_INSERT races OFF;
GO

SET IDENTITY_INSERT tickets ON;
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (1,1,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (2,1,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (3,2,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (4,2,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (5,3,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (6,3,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (7,4,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (8,4,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (9,5,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (10,5,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (11,6,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (12,6,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (13,7,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (14,7,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (15,8,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (16,8,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (17,9,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (18,9,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (19,10,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (20,10,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (21,11,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (22,11,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (23,12,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (24,12,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (25,13,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (26,13,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (27,14,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (28,14,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (29,15,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (30,15,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (31,16,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (32,16,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (33,17,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (34,17,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (35,18,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (36,18,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (37,19,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (38,19,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (39,20,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (40,20,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (41,21,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (42,21,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (43,22,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (44,22,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (45,23,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (46,23,N'VIP',450.0,100);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (47,24,N'Regular',120.0,500);
INSERT INTO tickets (id,race_id,category,price,capacity) VALUES (48,24,N'VIP',450.0,100);
SET IDENTITY_INSERT tickets OFF;
GO
