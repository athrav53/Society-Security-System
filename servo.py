from gpiozero import AngularServo
from time import sleep

servo = AngularServo(24, min_pulse_width=0.0006, max_pulse_width=0.0023)

while (True):
    # Move servo1 to -90 degrees (right)
##    #sleep(3)
    print("Servo1 at 0 degrees")
    servo.angle = -90
    sleep(2)
##    # Move servo1 to 0 degrees (centre)
    print("Servo1 at 90 degrees")
    servo.angle = 0
    sleep(2)
    # Move servo1 to 0 degrees (left)
    print("Servo1 at 180 degrees")
    servo.angle = 90
    sleep(2)

#    servo.angle = -90
#    sleep(1)