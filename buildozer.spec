[app]
title = PyOut Lite
package.name = pyoutlite
package.domain = com.andy
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,wav,txt,svg,zip,obj,mpg,json,glsl,gif,ogg,mp3,ttf,rst,md,csv
version = 0.8
requirements = python3,kivy==2.3.0,plyer,pyjnius,android,pygments
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a
android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.permissions = INTERNET,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,VIBRATE,CAMERA
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
