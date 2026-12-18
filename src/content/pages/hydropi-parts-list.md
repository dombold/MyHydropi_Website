---
title: "Hydropi – Parts List"
description: "Here’s a list of all the materials that I used to make the Hydropi Pool Monitor."
date: "2016-11-27"
updated: "2019-05-30"
---

Here’s a list of all the materials that I used to make the [Hydropi Pool Monitor](/overview/).

---

## The Hardware

## Sensors Connected

- [Raspberry Pi](http://amzn.to/2g4DJkb) (Rev 2 or 3)
- [Raspberry Pi power supply](http://amzn.to/2gtlnGJ)
- [USB WiFi adaptor](http://amzn.to/2fAcLxc) (required for non Rev 3 Raspberry Pi’s)
- [8Gb Micro SD](http://amzn.to/2g4x4GF) card

The 4 items above can also be purchased in a variety of kits

- [Breadboard](http://amzn.to/2fmbIFJ)
- [Jumper wires](http://amzn.to/2fmb23g)

### Sensors

- 2 x DS18B20 [Temperature Sensors](http://amzn.to/2gtIR1Y)

Atlas Scientific Sensor Circuits

- [pH](http://amzn.to/2fmdJ4E)
- [Oxidation Reduction Potential](http://amzn.to/2gtHkZD) (ORP)
- [Electrical Conductivity](http://amzn.to/2g4vQvi) (EC)
- [Temperature Sensor](http://www.atlas-scientific.com/product_pages/circuits/ezo_rtd.html) (Optional)

Atlas Scientific Sensors

- [pH](http://amzn.to/2gtOw8b)
- [Oxidation Reduction Potential](http://amzn.to/2g4zCVt) (ORP)
- [Electrical Conductivity](http://amzn.to/2g4AlGb) (EC)
- [Temperature Sensor](http://www.atlas-scientific.com/product_pages/probes/pt1000.html) (Optional)

These can also be bought as kits that include the circuit, BNC socket, sensor and calibration liquids all in one

 pH Kit

 Electrical Conductivity (EC) Kit

 Oxidation Reduction Potential (ORP) Kit

[![Atlas Scientific Temperature Kit](/images/uploads/2017/02/temp-kit.png)](http://www.atlas-scientific.com/product_pages/kits/temp_kit.html)Temperature Kit

Atlas Scientific’s documentation states that their pH, ORP and EC circuits will work with any off the shelf BNC probes, I haven’t tried connecting any other probes to the circuits so I can’t say whether they will work or not but if your budget doesn’t stretch to the Atlas probes the [Neptune](http://amzn.to/2fAlZJH) series of probes are cheaper and appear to have good reviews.

- 3 x [Sensor circuit mount to BNC board](https://www.atlas-scientific.com/product_pages/components/ezo-carrier-board.html)
- 2 x [Power isolation circuits](https://www.atlas-scientific.com/product_pages/circuits/basic-ezo.html)

Note that some [soldering](/soldering-for-the-raspberry-pi/) may be required to add header pins to these circuit boards depending on how you decide to connect them to your Pi. Here are my recommendations of the best value [temperature controlled soldering irons](/soldering-irons-for-electronics/).

The 2 items above are now incorporated in one board providing both [power isolation and sensor circuit](https://www.atlas-scientific.com/product_pages/components/single_carrier_iso.html) mounting, this will free up a lot of breadboard space and also save you money, you will need one for each sensor you are connecting.

### Electronic Components

- 4 x [2.2kΩ Resistors](http://amzn.to/2gtMsNB)
- 4 x [2N3904 NPN](http://amzn.to/2gtFXu0) Transistors

### AC Power

Working with AC current is Dangerous, Please exercise extreme caution and preferably consult a professional to make any high voltage connections. Always disconnect from the mains when not in use and mount in a secure sealed plastic container.

- [4 Way relay module](http://amzn.to/2gtvH1s)
- Surface Mount AC power socket (Country specific, required to plug in the Pi power supply)

For the following 3 items I basically bought one of [these](https://www.bunnings.com.au/arlec-4-outlet-power-garden-stake_p4420017) and broke it down to use it’s parts, I’m sure that something similar is available in most countries with the required socket type.

- [10A circuit breaker](http://amzn.to/2sYizLy) or [20A circuit breaker](http://amzn.to/2sYiMhO)
- 4 x [AC outlets](http://amzn.to/2sDU2sC) (US)
- [AC power cable](http://amzn.to/2sDZ08D) (US)

When it comes to AC power the required items are quite country specific so I have only placed links as examples, you will need to do your own research to find the appropriate parts for your project,  and again if you are not use to working with AC power then please get the advice of a professional.

### Miscellaneous

- [Wire Connector Screw Terminal Barrier Block](http://amzn.to/2g4RQGm)
- 1 x [plastic enclosure 250(l)x210(w)x130(h)](http://amzn.to/2gL4StI) (Minimum)
- 1.5mm (16 AWG) AC power cabling (Available from most hardware or electronic stores)
- [Electrical Insulated Crimp Terminals](http://amzn.to/2gtUAxp)
- [Waterproof Cable Glands](http://amzn.to/2gu5KSP)
- [M3 Plastic mounting nuts, bolts and standoff’s](http://amzn.to/2fA8rhn)
- [Cable ties](http://amzn.to/2fRlqwb)

### Tools (Optional)

- [Soldering Iron](/soldering-irons-for-electronics/)
- [Electrical Insulated Terminal Crimper](http://amzn.to/2gtErEy)
- [Electronics Tool Kit](http://amzn.to/2fAqF25)

## Software

- [Raspian](https://www.raspberrypi.org/downloads/)
- [Apache Web Server](/configure-a-raspberry-pi-web-server/)
- [MySQL](/relay-timer-using-a-mysql-database/)
- [PhpMyAdmin](/install-phpmyadmin-on-a-raspberry-pi/)
- [Ninja IDE](http://ninja-ide.org/downloads/) (Optional, used for writing python code)
- [WeBuilder](https://www.webuilderapp.com/) (Optional, used for coding webpages)
- [Bootstrap 4](http://getbootstrap.com/) (Optional, used as a CSS framework for styling webpages)

These are all the items that I used to create this project, obviously there are other possible arrangements, if you have thought’s feel free to leave a comment below.
