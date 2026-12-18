---
title: "Install PhpMyAdmin On A Raspberry Pi"
description: "To use phpMyAdmin you first need to configure a Web Server on your Pi to load the Apache web server and MySQL (MariaDB) database management system, this incl…"
date: "2016-06-12"
updated: "2019-08-23"
categories: ["pool-monitor", "projects", "software", "website"]
hero: "/images/uploads/2016/06/Database.jpg"
heroAlt: "phpMyAdmin and Raspberry Pi"
---

![PhpMyAdmin Logo](/images/uploads/2016/06/PhpMyAdmin_logo.png)In this tutorial I will show you how to install phpMyAdmin on a Raspberry Pi, [phpMyAdmin](https://www.phpmyadmin.net/) is a free tool that has been designed to allow for easy administration of MySQL via a browser. If you have never used a relational database like MySQL (MariaDB) then phpMyAdmin may seem quite confusing, I would suggest reading some MariaDB tutorials first.

To use phpMyAdmin you first need to [configure a Web Server on your Pi](configure-a-raspberry-pi-web-server) to load the Apache web server and MySQL (MariaDB) database management system, this includes making sure that you have a root MySQL (MariaDB) account and a password. Without these things already loaded onto your Pi you will not be able to install phpMyAdmin.

To configure the Pi I am assuming that you are running the latest version of [Raspbian](https://www.raspberrypi.org/downloads/raspbian/) and have the ability to connect to your Pi either through SSH with [Putty](http://www.chiark.greenend.org.uk/~sgtatham/putty/download.html) and FTP with [Filezilla](https://filezilla-project.org/),  or directly with a keyboard and monitor if you haven’t set-up your Pi yet then check out my [getting started](getting-started) section.

## Materials

In this tutorial I will be using the following materials:

- [Raspberry Pi](https://amzn.to/2NRgaOA)(2, 3 or 4)
- [Micro SD Card](https://amzn.to/2Sbdjyn)
- [Power Supply](https://amzn.to/2xFmIVq)
- [Ethernet Cable](http://amzn.to/2l2MVVJ) or Wi-Fi Dongle (Wi-Fi is onboard the Pi 3 and 4)
- [Raspberry Pi Case](/10-best-raspberry-pi-3-cases-2017/) (Optional)

## Install PhpMyAdmin

To begin, ensure that Raspbian is running the latest packages by executing the following commands

```bash
sudo apt update
sudo apt dist-upgrade
sudo apt autoremove
sudo apt clean
```

To install PhpMyAdmin on the Pi we need to import and activate the following package

```bash
sudo apt install phpmyadmin
```

During the install you will be presented with the following screen asking what type of server you are running, select “apache2” and continue

![PHPMyAdmin Select Server Type Screenshot](/images/uploads/2016/06/PHPMyAdmin-Select-Server-Type.png)

Next we will need to configure phpMyAdmin to connect the MySQL database. If you have already created a database you can just select Yes and continue, if not then go back to the [Web Server configuration](configure-a-raspberry-pi-web-server) tutorial and install MySQL (MariaDB).

<span class="img-missing">Image not preserved: PHPMyAdmin Config Select Screenshot</span>

When requested create a password for phpMyAdmin and select “OK”, while it can be the same, to improve the security of the MySQL (MariaDB) server consider a different password, just make sure that you remember what it is.

<span class="img-missing">Image not preserved: PHPMyAdmin Password Screenshot</span>

You will now be requested to confirm the password. For security reasons phpMyAdmin will not allow you to login as the root user, to overcome this you will need to create a new user.

Open MySQL using the root user

```bash
sudo mysql -p -u root
```

Then create a database, in this case, we will call it “hydropidb”

```sql
CREATE DATABASE hydropidb;
```

Next, we will create a new user and password, for this example, the username will be “piuser” and the password will be “pipasswd”

```sql
CREATE USER 'piuser'@'localhost' IDENTIFIED BY 'pipasswd';
```

Now that the new user has been created we will grant all privileges to this user so that you can work with the database.

```sql
GRANT ALL PRIVILEGES ON hydropidb.* TO 'piuser'@'localhost';
```

In order to enable the new user to access the new database, we have to flush the privileges table with the following command. Once completed “Quit” out of the MySQL program

```text
FLUSH PRIVILEGES;
QUIT;
```

Log back into MySQL as the new user to confirm access.

```bash
mysql -p -u piuser
QUIT;
```

## Configure Apache for PhpMyAdmin

With phpMyAdmin now added we need to go back to the Apache server and let it know about the new installation, to do this we will need to edit the apache2.conf file on the Pi with the following command.

```bash
sudo nano /etc/apache2/apache2.conf
```

Scroll to the bottom of the file and add the following line

```text
Include /etc/phpmyadmin/apache.conf
```

Press Ctrl+X, Y and enter to save the changes. Next, we will restart the Apache server to activate our changes

```bash
sudo service apache2 restart
```

After the server has restarted you should now be able to access phpMyAdmin using a web browser. Open up a browser session and in the address bar enter your IP address followed by phpMyAdmin, eg.

```text
192.168.1.20/phpmyadmin
```

You will be presented with a login screen where you enter the user and password you just created.

![PHPMyAdmin Login Page Screenshot](/images/uploads/2016/06/PHPMyAdmin-Login-Page.png)

Once logged in you will be presented with the database management screen shown below.

<span class="img-missing">Image not preserved: PHPMyAdmin Main Page Screenshot</span>

At this stage phpMyAdmin has been installed successfully and you now have a visual interface to your database, If you would like to learn more about MySQL (MariaDB) and the commands to manage the database then I recommend [TutorialsPoint](https://www.tutorialspoint.com/mariadb/index.htm) who offer a wide range of excellent MariaDB tutorials, all for free.

If you have any thought’s about this article, improvements or errors let me know in the comments below and if you found this helpful, why not share it with others.

[← Setup A Raspberry Pi Web Server](/configure-a-raspberry-pi-web-server/)

[Send Email with a Raspberry Pi and Python →](/send-email-with-a-raspberry-pi-and-python/)
