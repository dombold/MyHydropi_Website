---
title: "Set Up a Raspberry Pi I2C Temperature Sensor"
description: "There are several temperature sensors that are available for your Raspberry Pi one of the most popular being the DS18B20, however, if you are looking for an …"
date: "2016-07-17"
updated: "2019-08-23"
categories: ["hardware", "pool-monitor", "projects", "sensors"]
hero: "/images/uploads/2016/06/thermometer.jpg"
heroAlt: "Raspberry Pi Temperature Sensor"
---

[![Atlas Scientific Temperature Sensor Kit](/images/uploads/2016/07/temp-kit.png)](https://amzn.to/2SIHEV5)There are several temperature sensors that are available for your Raspberry Pi one of the most popular being the [DS18B20](/ds18b20-temperature-sensor-on-a-raspberry-pi/), however, if you are looking for an I2C connected temperature sensor then the Atlas Scientific RTD Temperature sensor is an excellent option. If your project already involves the use of other I2C sensors then this can be easily added in parallel without using any additional GPIO pins on your Pi. This sensor also provides onboard logging capabilities and provides readouts in either Celsius, Fahrenheit or Kelvin, with the addition of a [thermowell](http://amzn.to/29FlcW2) you will be able to insert your temperature probe into your plumbing.

To configure the Pi I am assuming that you are running the latest version of [Raspbian](https://www.raspberrypi.org/downloads/raspbian/) and have the ability to connect to your Pi either through SSH with [putty](http://www.chiark.greenend.org.uk/~sgtatham/putty/download.html) and FTP with [Filezilla](https://filezilla-project.org/) or directly with a keyboard and monitor. If you haven’t set-up your Pi yet then check out my [getting started](/getting-started/) section.

## Materials

In this tutorial I will be using the following materials:

- [Raspberry Pi](https://amzn.to/2JrkZJY) (2, 3 or 4)
- [Micro SD Card](https://amzn.to/2Sbdjyn)
- [Power Supply](https://amzn.to/2xFmIVq)
- [Atlas Scientific Temperature Sensor Kit](https://amzn.to/2SIHEV5)
- [Breadboard](http://amzn.to/2kAS0If)
- [Jumper Wires](http://amzn.to/2jNiS8b)
- [Adafruit T-Cobbler Plus](https://amzn.to/2S8RFL3) (Optional)
- [Raspberry Pi Case](/10-best-raspberry-pi-3-cases-2017/) (Optional)

The first thing we need to do is enable the I2C modules on the RPi. This is done by entering the following at the command prompt to start the configuration tool.

```bash
sudo raspi-config
```

select option 9 – Advanced Options  
select option A7 – I2C  
select “Yes” for all the questions and reboot the RPi

```bash
sudo reboot
```

**Note:** The GPIO pins 2&3 on the Pi have now been configured as the Serial Data Line (SDA) and Serial Clock Line (SCL) for use by the I2C protocol.

After the reboot open the terminal and ensure that all the Raspbian packages are up to date, enter the following

```bash
sudo apt update
sudo apt dist-upgrade
sudo apt autoremove
sudo apt clean
```

Next, check/add the i2c tools package

```bash
sudo apt install i2c-tools
i2cdetect -y 1
```

This should produce the following without the sensor attached.

![Raspberry Pi I2C detect screen capture](/images/uploads/2016/06/i2c-detect.png)

Now that we have our I2C module working correctly we can go ahead and connect our temperature sensor. When describing the physical pin connections I will be following the GPIO pin numbering convention shown below.

![Raspberry Pi GPIO pin number layout](/images/uploads/2016/06/gpio-numbers-pi2.png)

Firstly we need to get the temperature circuit into the correct mode, when delivered the temperature circuit will be in UART (serial) mode, the temperature circuit has to be manually switched from UART mode to I2C mode. When this is done the temperature circuit will have its I2C address set to 102 (0x66).

Using your breadboard perform the following actions

- Cut the power to the device
- Disconnect any jumper wires going from TX and RX to the Pi
- Short the PRB pin to the TX pin
- Power the device
- Wait for LED to change from Green to Blue
- Remove the short from the probe pin to the TX pin
- Power cycle the device

![Atlas Scientific Temperature sensor I2C Manual Change Flow Diagram](/images/uploads/2016/07/temp-manual-i2c-config.png)

The device is now I2C mode.

The Pi and temperature circuit are now configured so we can go ahead and connect it all together

![Atlas Scientific Temperature Sensor to Raspberry Pi Circuit diagram](/images/uploads/2016/07/temp-cct-pic.png)

Assuming that all of the parts are now mounted on your breadboard

- Connect the GND pin of the temperature circuit to the ground pin of your RPi.
- Connect the TX(SDA) pin to GPIO pin 2.
- Connect the RX(SCL) pin to GPIO pin 3.

**Note:** Do Not Use jumper wires for these connections or your readings will not be accurate.![Atlas Scientific Temperature Sensor Correct Connection](/images/uploads/2016/07/Temp-Circuit-Connection-OK-e1468739024418.png)  
 ![Atlas Scientific Temperture Sensor Incorrect Connection](/images/uploads/2016/07/Temp-Circuit-Connection-NotOK.png)

- The PRB and PGND pins should be connected via your breadboard to the center and shield pins of your BNC connector.
- Finally, power your temperature circuit by connecting the Vcc pin to the +3.3V pin.

You can now run a quick test to prove that we are set up correctly, from the command prompt enter the following:

```bash
i2cdetect -y 1
```

you should see the following response, if not then check your connections, ensure the light on the temperature circuit is blue and reboot your Pi.

![Raspberry Pi with 4 sensors I2C detect screen capture](/images/uploads/2016/07/i2cdetect-4-sensor-output.png)

In the image above I have 4 sensors connected to my Pi, the Temperature sensor connection is indicated by Hex value 66. The factory preset address for the pH sensor is 102 or 66 in hexadecimal as mentioned above, if you have more than 1 temperature circuit connected then you will need to specify a different value. To do this we need to add some python code to our Pi.

Atlas Scientific provides the python code that I will be using here for interfacing with the temperature circuit.

We start by importing the required python modules

```python
import io # used to create file streams
import fcntl # used to access I2C parameters like addresses
import time # used for sleep delay and timestamps
import string # helps parse strings
```

Next, we add the class code to interface with the temperature circuit (or any other Atlas Scientific circuit for that matter)

```python
class atlas_i2c:
    long_timeout = 1.5  # the timeout needed to query readings & calibrations
    short_timeout = .5  # timeout for regular commands
    default_bus = 1  # the default bus for I2C on the newer Raspberry Pis,
                     # certain older boards use bus 0
    default_address = 102  # the default address for the Temperature sensor

    def __init__(self, address=default_address, bus=default_bus):
        # open two file streams, one for reading and one for writing
        # the specific I2C channel is selected with bus
        # it is usually 1, except for older revisions where its 0
        # wb and rb indicate binary read and write
        self.file_read = io.open("/dev/i2c-" + str(bus), "rb", buffering=0)
        self.file_write = io.open("/dev/i2c-" + str(bus), "wb", buffering=0)

        # initializes I2C to either a user specified or default address
        self.set_i2c_address(address)

    def set_i2c_address(self, addr):
        # set the I2C communications to the slave specified by the address
        # The commands for I2C dev using the ioctl functions are specified in
        # the i2c-dev.h file from i2c-tools
        I2C_SLAVE = 0x703
        fcntl.ioctl(self.file_read, I2C_SLAVE, addr)
        fcntl.ioctl(self.file_write, I2C_SLAVE, addr)

    def write(self, string):
        # appends the null character and sends the string over I2C
        string += "�"
        self.file_write.write(string)

    def read(self, num_of_bytes=31):
        # reads a specified number of bytes from I2C,
        # then parses and displays the result
        res = self.file_read.read(num_of_bytes)  # read from the board
        # remove the null characters to get the response
        response = list([x for x in res])
        if(ord(response[0]) == 1):  # if the response isnt an error
            # change MSB to 0 for all received characters except the first
            # and get a list of characters
            char_list = map(lambda x: chr(ord(x) & ~0x80), list(response[1:]))
            # NOTE: having to change the MSB to 0 is a glitch in the
            # raspberry pi, and you shouldn't have to do this!
            # convert the char list to a string and returns it
            return "Command succeeded " + ''.join(char_list)
        else:
            return "Error " + str(ord(response[0]))

    def query(self, string):
        # write a command to the board, wait the correct timeout,
        # and read the response
        self.write(string)

        # the read and calibration commands require a longer timeout
        if((string.upper().startswith("R")) or
           (string.upper().startswith("CAL"))):
            time.sleep(self.long_timeout)
        elif((string.upper().startswith("SLEEP"))):
            return "sleep mode"
        else:
            time.sleep(self.short_timeout)

        return self.read()

    def close(self):
        self.file_read.close()
        self.file_write.close()
```

Finally, we will add our main program

```python
def main():
    device = atlas_i2c()  # creates the I2C port object, specify the address
                          # or bus if necessary
    print ">> Atlas Scientific sample code"
    print ">> Any commands entered are passed to the board via I2C except:"
    print (">> Address,xx changes the I2C address the Raspberry Pi "
    "communicates with.")
    print (">> Poll,xx.x command continuously polls the board every "
    "xx.x seconds")
    print (" where xx.x is longer than the %0.2f second "
    "timeout." % atlas_i2c.long_timeout)
    print " Pressing ctrl-c will stop the polling"

    # main loop
    while True:
        myinput = raw_input("Enter command: ")

        # address command lets you change which address
        # the Raspberry Pi will poll
        if(myinput.upper().startswith("ADDRESS")):
            addr = int(string.split(myinput, ',')[1])
            device.set_i2c_address(addr)
            print ("I2C address set to " + str(addr))

        # contiuous polling command automatically polls the board
        elif(myinput.upper().startswith("POLL")):
            delaytime = float(string.split(myinput, ',')[1])

            # check for polling time being too short,
            # change it to the minimum timeout if too short
            if(delaytime < atlas_i2c.long_timeout):
                print ("Polling time is shorter than timeout, setting "
                "polling time to %0.2f" % atlas_i2c.long_timeout)
                delaytime = atlas_i2c.long_timeout

            # get the information of the board you're polling
            info = string.split(device.query("I"), ",")[1]
            print ("Polling %s sensor every %0.2f seconds, press ctrl-c "
            "to stop polling" % (info, delaytime))

            try:
                while True:
                    print device.query("R")
                    time.sleep(delaytime - atlas_i2c.long_timeout)
            except KeyboardInterrupt:  # catches the ctrl-c command,
                                       # which breaks the loop above
                print "Continuous polling stopped"

        # if not a special keyword, pass commands straight to board
        else:
            try:
                print device.query(myinput)
            except IOError:
                print "Query failed"

if __name__ == '__main__':
    main()
```

All of this python code is available on my HydroPi [GitHub repository](https://github.com/dombold/MyHydroPi).

We now transfer our code to our chosen folder on the Pi using an FTP client and then run the program.

![Atlas Scientific Temperature Sensor Code screen capture](/images/uploads/2016/07/temperature-sensor-code.png)

The screenshot above shows that we are ready to start sending commands to our temperature circuit, to confirm that the sensor is now fully functioning we will enter the following command

```text
Poll,2.0
```

This will poll the sensor every 2 seconds and return the result until a ctrl-c command is entered as shown below, to stop the program enter ctrl-c again.

![Atlas Scientific Temperature Polling screen capture](/images/uploads/2016/07/temperature-sensor-code-polling-1.png)

With the sensor now working, there are also a series of other commands that we now have available to us to configure our probe. Above I have shown how to change the reading from Celsius to Fahrenheit.

#### Enable/disable the LED on the Temperature circuit:

L,1 – LED enable  
 L,0 – LED disable  
 L,? – Query the LED

#### Set the temperature scale required for output:

S,C – Sets the output of the sensor to Celsius (Default)  
 S,F – Sets the output of the sensor to Fahrenheit  
 S,K – Sets the output of the sensor to Kelvin  
 S,? – Queries the output temperature scale.

#### Take a single reading:

R – Returns a single result

#### Calibration:

The temperature circuit can be calibrated using a single point calibration. While this is possible, RTD temperature sensors have very predictable behavior at varying temperatures, because of this fact calibration is not absolutely required.

Cal,n – Where n is any temperature  
 Cal,clear – Clears all calibration data  
 Cal,? – Query the calibration

#### Circuit Address Change:

I2c,n – n is the new decimal address

Changes to the address of the circuit will cause a loss of connectivity until the python script is restarted with the new address.

#### Info, Status, Low Power and Factory Reset:

I – Device information  
 STATUS – Reports reason for last reboot and Vcc voltage  
 FACTORY – Factory reset. This will not change the communications protocol back to UART.  
 SLEEP – Enter a low power sleep state.

**Note:** Any command sent to the temperature circuit will wake it but 4 readings should be taken before considering them to be accurate.

The Temperature sensor circuit also provides for some additional settings that allow for the use of its internal data logger (up to 50 readings) and the protocol lock feature. More information on the configuration of the temperature circuit is available [here](https://www.atlas-scientific.com/_files/_datasheets/_circuit/EZO_RTD_Datasheet.pdf).

There we have it, you have now configured your Pi to interface with the Atlas Scientific Temperature Sensor.

If you have any thought’s about this article, improvements or errors let me know in the comments below and if you found this helpful, why not share it with others.

[← Raspberry Pi Relay Controller](/relay-timer-using-a-mysql-database/)

[Hosting a Website on a Raspberry Pi →](/hosting-a-website-on-a-raspberry-pi/)
