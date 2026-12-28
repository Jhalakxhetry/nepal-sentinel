# Nepal Sentinel
Watch me build it live: [Youtube Video] (https://youtube.com/playlist?list=PLKHeFGoMobKA&si=COtI2P7TOlqTJffz)

Data contracts and anamoly detection for Nepal weather and air quality data (model estimates from [Open-Meteo](https://open-meteo.com/), CC by 4.0; air quality from CAMS).

Fault injection, 20 samples rows per fault: 118 of 120 caught, Missed: one Fahrenheit temperature and one 5x PM2.5 value. 1 of 20 unchanged rows was flagged.

Run: 'pip install -r requirements.txt', then 'python pipeline.py', 'python detect.py', 'python faults.py'
