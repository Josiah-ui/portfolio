CREATE DATABASE Portfolio;
GO
USE Portfolio;
GO

CREATE TABLE Projects (
    Id          INT IDENTITY(1,1) PRIMARY KEY,
    Title       NVARCHAR(120)  NOT NULL,
    Description NVARCHAR(500)  NOT NULL,
    Tags        NVARCHAR(200)  NOT NULL,
    Url         NVARCHAR(300)  NULL
);

CREATE TABLE Messages (
    Id        INT IDENTITY(1,1) PRIMARY KEY,
    Name      NVARCHAR(100)  NOT NULL,
    Email     NVARCHAR(150)  NOT NULL,
    Body      NVARCHAR(2000) NOT NULL,
    CreatedAt DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME()
);

INSERT INTO Projects (Title, Description, Tags, Url)
VALUES (N'Snake game',
        N'A Snake game written in Python, from my collection of practice projects.',
        N'Python',
        N'https://github.com/Josiah-ui/python-projects');
