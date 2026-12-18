---
title: "Raspbian Pixel User Interface"
description: "The Raspberry Pi foundation has recently released an upgrade to the User Interface (UI) for the Pi, it’s called PIXEL meaning “Pi Improved Xwindows Environme…"
date: "2016-09-30"
updated: "2019-08-23"
categories: ["raspbian", "software"]
hero: "/images/uploads/2016/06/raspberry-pi-logo.png"
heroAlt: "Top Half of Raspberry Pi Logo"
---

## Raspbian’s New UI – Pixel

The Raspberry Pi foundation has recently released an upgrade to the User Interface (UI) for the Pi, it’s called PIXEL meaning “Pi Improved Xwindows Environment, Lightweight”. The creator, Simon Long, says that this has been in the works for 2 years and the visual changes are very appealing. The [Raspberry Pi](http://amzn.to/2daF3xW) has always been based around the idea of simplicity and value and this included the UI, this update goes a long way to giving your Pi a much more polished feel and look.

<span class="img-missing">Image not preserved: Red Clouds</span>

The first change you’ll notice when booting up, gone is scrolling text of startup messages having been replaced with a simple splash screen which includes the version of the Raspian OS that is installed. Once the desktop appears, the first thing you’ll notice is that there is now a background image rather than the normal Raspberry Pi Logo. There are 16 images to choose from and they are located in **/usr/share/pixel-wallpaper/**, you can use the Appearance Settings from the main menu to choose which one you prefer.

<span class="img-missing">Image not preserved: Singapore Lasers</span>

As you would expect with all the visual updates the icons have also all been redone and are now included in the all the drop-down menus and in the words of the foundation “We wanted something that looked businesslike enough to be appropriate for those people who use the Pi desktop for serious work, but with just a touch of playfulness”. Along with the icons, the window frame has also been updated to provide a more modern and sleek appearance. One of the less obvious features is the replacement of the old yellow and red squares appearing in the top-right corner of the screen, which were indications of over temperature or under voltage. These have now been replaced with some new symbols, a lightning bolt for under voltage, and a thermometer for over-temperature making it a bit more obvious what is going on.

<span class="img-missing">Image not preserved: Raspbian drop down menu</span>

<span class="img-missing">Image not preserved: raspbian new window</span>

With the release of Pixel the raspberry pi team has also taken the opportunity to add some additional software, the RealVNC server and viewer has been added by default. There is also a new SenseHAT emulator application that will save you the cost of having to buy a SenseHAT or give you the opportunity to try it’s features before you buy. Finally, they have also added Chromium in as the main browser to replace Epiphany, preinstalled are a couple of extensions, the uBlock Origin adblocker should keep adverts from slowing down the browser, and the h264ify extension forces YouTube to serve videos in a format which can be accelerated by the Pi’s hardware. All of this should hopefully make for a much nicer browsing experience.

<span class="img-missing">Image not preserved: pixel-sensehat</span>

The Raspbian + PIXEL image is available from the [Downloads](https://www.raspberrypi.org/downloads/) page of the Raspberry Pi Foundation website.

To update an existing Jessie image, type the following at the command lines

```bash
sudo apt update
sudo apt dist-upgrade
sudo apt install -y rpi-chromium-mods
sudo apt install -y python-sense-emu python3-sense-emu
sudo apt install -y python-sense-emu-doc realvnc-vnc-viewer
```

If you use your Pi in an embedded project or as a headless system then the impact of Pixel probably won’t be very great, however if you are someone who uses the Pi to learn coding or as a basic desktop PC then this update will be greatly appreciated as it really does improve the look and feel of Raspbian.

If you have any thought’s about this article, improvements or errors let me know in the comments below and if you found this helpful, why not share it with others.

[← Exploring Raspberry Pi - Book Review](/exploring-raspberry-pi-book-review/)

[How to Connect an LED and Button to a Raspberry Pi →](/connect-an-led-and-button-to-a-raspberry-pi/)
