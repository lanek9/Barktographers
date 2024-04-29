# Barktographers #
ME Senior Design Barktographers Project - Software Repo

### 2D Map Generation ###

* in catkin_ws/src/realsense-ros-ros1-legacy/realsense2_camera/launch/opensource_tracking.launch - change line 33 <arg name="rtabmapviz" value="false"/>  value to true to launch the RTAB Map Viewer (this zip folder should have been installed during setup and can be found in Releases)




### Initial Setup ###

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
* Clone the realsense ros1 repo package
```
  cd catkin_ws
```
```  
  git clone https://github.com/IntelRealSense/realsense-ros.git
```






### RealSense on Pi and Laptop ###

* Plug in RealSense and external keyboard to Pi, connect pi to external monitor, boot Pi

* Once logged into Pi, connect to WiFi network

* On laptop - ping Pi to see if it is connected to network (look for data being transmitted after following command)
```  
  ping 192.168.1.186
```
* ssh into the Pi via laptop
```  
  ssh ubuntu@192.168.1.186
```
```  
  dogmap407
```


#### IN PI TERMINAL (Pi IP) ####
```  
  export ROS_MASTER_URI=http://192.168.1.186:11311
```
```  
  export ROS_IP=192.168.1.186
```


#### IN LAPTOP TERMINAL (Computer IP) ####
```
  export ROS_MASTER_URI=http://192.168.1.186:11311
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
  source /home/ubuntu/catkin_ws/devel/setup.bash
```
* Launch RealSense Camera
```
  cd catkin_ws
```
```
  roslaunch realsense2_camera rs_camera.launch enable_color:=true enable_depth:=true filters:=pointcloud align_depth:=true enable_pointcloud:=true
```


#### LAPTOP TERMINAL ####
```
  rviz
```  
* Under displays

  Fixed Frame - select camera_link
  
  add Image - select image topic /camera/color/image_raw 
  
  add PointCloud2 - topic /camera/depth/color/points
  

### RealSense on Laptop Only ###

* Plug in realsense to laptop

* terminal
```
  cd catkin_ws
```
```  
  roslaunch realsense2_camera rs_camera.launch enable_color:=true enable_depth:=true filters:=pointcloud align_depth:=true enable_pointcloud:=true
```
* additional terminal
```
  rviz
```  
* Under displays

  Fixed Frame - select camera_link
  
  add Image - select image topic /camera/color/image_raw
  
  add PointCloud2 - topic /camera/depth/color/points





