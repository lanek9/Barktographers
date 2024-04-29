# Barktographers #
ME Senior Design Barktographers Project - Software Repo

### 2D Map Generation ###

* in catkin_ws/src/realsense-ros-ros1-legacy/realsense2_camera/launch/opensource_tracking.launch - change line 33  value to true to launch the RTAB Map Viewer (this zip folder should have been installed during setup and can be found in Releases)
```
<arg name="rtabmapviz" value="true"/>
```

* Run Launch file opening RTAB Mapper
```
  roslaunch camera_test path_planning.launch room_number:=3
```
  - Map the area, verify all areas are complete in the RTAB Map Viewer - CTRL C when done with mapping
  - Check the map
    ```
    cd ~/.ros
    ```
    ```
    rtabmap-databaseViewer rtabmap.db
    ```
  - In the Viewer - View - check 3D view and Occupancy Grid, and check 2d Map in the check boxes under the displays 
  - To export the 3D point cloud - File - Export 3D map (export as .pcd to a local folder) view exported pcd with pcl_viewer package (example below - change .pcd to file name and ensure file path is correct)
    ```
    pcl_viewer /home/barktographers/catkin_ws/src/Barktographers/camera_test/cloud_test.pcd
    ```
  - To export the 2D map - File - Export optimized 2D map (export to local folder - will export the map as .pgm and will export .yaml for map details.) Change the map location and name to the new map in the path_planning.launch file
* Once the mapping is finished, change the RTAB Map Viewer argument back to false in the opensource_tracking.launch file
  ```
  <arg name="rtabmapviz" value="false"/>
  ```

### ArUco Tag Generation ###

> [!NOTE]
> ArUco Tag is listed in /Barktographers/camera_test/json/aruco_tags_info.json - the coordinates are found running the path_planning.launch and echoing the /clicked_point topic in RVIZ, placing the published point where you want the tag in the environment and updating the coordinates from that topic in the json file


* The tags are in /Barktographers/camera_test/aruco_tags
  
* To generate new tags - generate_aruco.py - change the /json_file location to the local folder, change num_tags to desired number of tags to generate, update output_folder
  ```
  cd /home/barktographers/catkin_ws/src/Barktographers/camera_test/scripts
  ```
  ```
  python3 camera_test generate_aruco.py
  ```
* will generate the tags in the output_folder defined in the script


### Path Planning ###
* Future work should fine tune the Path Planning - issues found with the local cost map not updating correctly and lagging behind the robot position
  
### Occupancy Grid Generation ###
* Issues found with the Z axis constantly increasing to produce a staircase like effect with the map cloud and occupancy grid when moving the camera throughout the environment
* Adjusting the UKF parameters in the opensource_tracking.launch file helped, but need to be tuned more to find the correct parameter values to resolve the issue
* RTAB Mapper also handles the map cloud and occupancy grid generation 

### Localization ###
* Localization using the ArUco tags as waypoints was in progress - the team was able to get the robot model to move to the new estimated pose once the camera scanned the tag and determined the distance and orientation from the tag, then a new path was planned from the estimated pose to the goal point. The issues remain in that the camera stream from the RealSense never moves from the original spawn point to that estimated robot pose. Also, the transforms between ArUco tag, RVIZ, and the camera_link need to be revisited - the robot model blinks, appears twisted at the wrong orientation, and flashes between two locations once it has been moved to the estimated pose.



> [!WARNING]
> Change all file path locations in the scripts to the correct file path or the scripts will crash and throw multiple errors





