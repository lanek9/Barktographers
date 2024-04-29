# Barktographers #
<br>
ME Senior Design Barktographers Project (2023-2024) - Software Repo 
<br>
<br>

----------------------------
## Setup Ubuntu on Pi ##
- Flash Ubuntu on SD card <br>
      https://ubuntu.com/tutorials/how-to-install-ubuntu-on-your-raspberry-pi#1-overview
> [!IMPORTANT]
> Click the Raspberry Pi Imager for Ubuntu - this will automatically install the Imager
<br>
<br>

* Start the imager
        ![Raspberry Pi Imager](https://ubuntucommunity.s3.us-east-2.amazonaws.com/original/2X/1/1443a1624b2c3e4f48bc2ec18dbadbdfb052f636.png)
      
  - **Rapsberry Pi Device:**  Raspberry Pi 4
  - **Operating System:**  Other general purpose OS - Ubuntu - **Ubuntu Server 20.04 LTS (64-bit)**
  - **Storage:**  Mounted SD Card
  * Insert SD card into pi, need monitor, mouse and keyboard, plug in ethernet, power on 
  * login with username and password

<br>

* Ensure ethernet is connected and working
  ```
  sudo dhclient eth0
  ```
* Test internet access - if bytes are being reported, the ethernet connection is working
  ```
  ping -c 4 google.com  
  ```
* update
  ```
  sudo apt-get update
  ```
* upgrade
  ```
  sudo apt-get upgrade
  ```
* intall full ubuntu desktop
  ```
  sudo apt install ubuntu-desktop
  ```
* reboot
  ```
  sudo reboot
  ```
### Connect to WiFi on Pi ###
*  set wifi settings
  ```
  sudo nano /etc/netplan/50-cloud-init.yaml
  ```
* 50-cloud-init.yaml file    **(change SSID and password to your network and password names and ensure proper indentation in file)**
```
# This file is generated from information provided by the datasource. Changes
# to it will not persist across an instance reboot. To disable cloud-init's
# network configuration capabilities, write a file
# /etc/cloud/cloud.cfg.d/99-disable-network-config.cfg with the following:
# network: {config: disabled}
network:
    ethernets:
        eth0:
            dhcp4: true
            optional: true
    version: 2
    wifis:
        wlan0:
            dhcp4: true
            optional: true
            access-points:
                "SSID_name":
                    password: "WiFi_password"
```
* apply wifi settings  
  ```
  sudo netplan apply
  ```
* test connection
  ```
  ping -c 4 google.com
  ```
 * Output to ping: 64 bytes from ......
<br>


 **OR - Change settings through wpa supplicant**
 ```
 sudo nano /etc/wpa_supplicant/wpa_supplicant.conf
 ```
 ```
 network={
     ssid="EagleNet"
     key_mgmt=NONE
}
```
```
sudo dhclient wlan0
```
```
ping -c 4 google.com)
```
<br>

-------------------------------------------------
## Initial ROS Setup ##

* Install ROS1 for Ubuntu 20.04
  http://wiki.ros.org/noetic/Installation/Ubuntu

* Install RealSense SDK 2.0 (Follow install instructions on site)

  https://dev.intelrealsense.com/docs/compiling-librealsense-for-linux-ubuntu-guide

* Install PointCloud Library package
```
sudo apt-get install ros-noetic-pcl-ros
```
* Install ros wrapper for realsense
```
sudo apt-get install ros-noetic-realsense2-camera
```
```
sudo apt-get install ros-noetic-realsense2-description
```
* Install transform package
```
sudo apt-get install ros-noetic-tf2-ros
```
* Install rtabmap
```
sudo apt install ros-noetic-rtabmap-ros

```

* Clone Robotics Pico Degree repo for navigation stack
```
cd catkin_ws/src
git clone https://github.com/Soft-illusion/Robotics_PicoDegree.git
```

* Clone the ROS Wrapper for Intel RealSense Devices

Download **ros1-legacy** Folder from Releases Tab
```  
cd catkin_ws
cd src
```
Download and extract realsense-ros-ros1-legacy.zip folder into catkin_ws/src folder
```
catkin_make
```




-----------------------------------

## Run RealSense on Pi and Laptop ##

* Plug in RealSense and external keyboard to Pi, connect pi to external monitor, boot Pi

* Once logged into Pi, connect to WiFi network

> [!IMPORTANT]
> Laptop and Raspberry Pi MUST be on same WiFi network

* On Pi, check network configuration
```
ip a
```

* On laptop - ping Pi to see if it is connected to network (look for data being transmitted after following command)
* the IP address may be different - change to IP that prints when running ip a command
```  
ping 192.168.1.120
```
* ssh into the Pi via laptop
```  
ssh barktographers@192.168.1.120
```
```  
barktographers
```


#### IN PI TERMINAL (Pi IP) ####
```  
export ROS_MASTER_URI=http://192.168.1.120:11311
```
```  
export ROS_IP=192.168.1.120
```


#### IN LAPTOP TERMINAL (Computer IP) ####
```
export ROS_MASTER_URI=http://192.168.1.120:11311
```
```  
export ROS_IP=192.168.1.154
```


#### PI TERMINAL ####

* source workspace
```
source /opt/ros/noetic/setup.bash
```
```
source /home/barktographers/catkin_ws/devel/setup.bash
```
* Launch RealSense Camera
```
cd catkin_ws
```
* Room_number argument can be changed based on the destination goal - room ids, coordinates, and descriptions are in /Barktographers/camera_test/json/aruco_tags_info.json
```
roslaunch camera_test path_planning.launch room_number:=3
```


#### LAPTOP TERMINAL ####
```
rosrun rviz rviz -d /home/barktographers/catkin_ws/srcBarktographers/camera_test/rviz/real_time.rviz
```  
* Under displays

  Original Map - the loaded 2D Map from the /map topic

  Local Plan - Local plan in green from /move_base/TrajectoryPlannerROS/local_plan
  
  Global Plan - Global plan in blue from /move_base/TrajectoryPlannerROS/global_plan 
  
  Nav Plan - Planned path from start point to goal input in red from /move_base/NavfnROS/plan

  Robot Model - from the loaded URDF

  Robot Footprint - from /move_base/local_costmap/footprint   - found in /catkin_ws/src/Barktographers/camera_test/config/costmap_common_params.yaml

  Local Cost Map - from /move_base/local_costmap/costmap - shows local cost map around the robot in magenta and light blue

  Global Cost Map - from /move_base/global_costmap/costmap - shows the global cost map with an inflation buffer along the black occupied cells

  RGB Image - from /camera/color/image_raw - shows the color RGB stream from the RealSense

  Depth Image - from /camera/depth/image_rect_raw - shows the original depth image from the RealSense in grayscale

  Aruco Scan - from /annotated_image - shows the RGB image but will show the detected ArUco tag when it comes in to frame with the axis, ID # and distance it is away from the camera (from detect_aruco.py)

  Object Distance - from /camera/depth/overlay - shows the colorized depth image with object detection and displays the object distance in inches on the image (from object_distance.py)

  Real Time Map - from /rtabmap/octomap_grid - shows the current real time map from the RealSense stream

  RTAB Occupancy Grid - from /rtabmap/octomap_binary - shows the occupancy grid in voxels

  RTAP Map Cloud - from /rtabmap/mapData - shows the color occupancy grid from the RealSense

  Marker - from /node4/aruco_markers - shows a red arrow to help see where the estimated pose is being placed when working on localization using the ArUco tags (from pose_test2.py)

  Point Cloud - from /camera/depth/color/points - shows the point cloud from the RealSense camera stream

## Run RealSense on Laptop Only ##

* Plug in realsense to laptop

* terminal
```
cd catkin_ws
```
```  
roslaunch camera_test path_planning.launch room_number:=3
```
* additional terminal to monitor specific node prints/warnings/errors
```
rosrun swri_console swri_console	
```  



* more detailed run operations are in develop


