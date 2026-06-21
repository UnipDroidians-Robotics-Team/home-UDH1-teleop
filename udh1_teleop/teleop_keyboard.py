# Copyright 2011 Brown University Robotics.
# Copyright 2017 Open Source Robotics Foundation, Inc.
# All rights reserved.
#
# Software License Agreement (BSD License 2.0)
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
#  * Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
#  * Redistributions in binary form must reproduce the above
#    copyright notice, this list of conditions and the following
#    disclaimer in the documentation and/or other materials provided
#    with the distribution.
#  * Neither the name of the Willow Garage nor the names of its
#    contributors may be used to endorse or promote products derived
#    from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

import threading
import time

import geometry_msgs.msg
import rcl_interfaces.msg
import rclpy
from pynput import keyboard

msg = """
    Teleop feito para o robo UDH1
    ===============[@]===============
    Pressione ou segure as teclas para mover:

    U | I | O
    J | K | L
    M | , | .
    ou
        W
    A | S | D

    - Clique: manda um comando
    - Segure: fica mandando enquanto segurar
    - Soltar: para (manda 0,0)
    - K: para imediatamente
    - ESC: sair
"""

linearBindings = {
    'i': 1.0,  'w': 1.0,
    ',': -1.0, 's': -1.0,
    'u': 0.6,  'o': 0.6,
    'm': -0.6, '.': -0.6,
}

angularBindings = {
    'j': 1.0, 'a': 1.0,
    'l': -1.0,  'd': -1.0,
    'u': 1.0,  'o': -1.0,
    'm': -1.0, '.': 1.0,
}

pressed_keys = set()
pressed_lock = threading.Lock()
running      = True
pub          = None
speed        = 0.5
turn         = 1.0
PUBLISH_RATE = 20.0   # Hz enquanto segura


def publish_twist(linear, angular):
    twist = geometry_msgs.msg.Twist()
    twist.linear.x  = linear  * speed
    twist.angular.z = angular * turn
    pub.publish(twist)


def compute(keys):
    linear  = max(-1.0, min(1.0, sum(linearBindings.get(k,  0.0) for k in keys)))
    angular = max(-1.0, min(1.0, sum(angularBindings.get(k, 0.0) for k in keys)))
    return linear, angular


# Thread que publica continuamente enquanto houver teclas pressionadas
def hold_loop():
    interval = 1.0 / PUBLISH_RATE
    while running:
        with pressed_lock:
            keys = set(pressed_keys)

        if keys:
            linear, angular = compute(keys)
            publish_twist(linear, angular)

        time.sleep(interval)


def on_press(key):
    try:
        k = key.char
    except AttributeError:
        return

    if k == 'k':
        with pressed_lock:
            pressed_keys.clear()
        publish_twist(0.0, 0.0)
        return

    if k not in linearBindings and k not in angularBindings:
        return

    with pressed_lock:
        pressed_keys.add(k)


def on_release(key):
    global running

    if key == keyboard.Key.esc:
        running = False
        return False

    try:
        k = key.char
    except AttributeError:
        return

    with pressed_lock:
        pressed_keys.discard(k)
        empty = len(pressed_keys) == 0

    # Ao soltar a ultima tecla, manda parada
    if empty:
        publish_twist(0.0, 0.0)


def main():
    global pub, speed, turn, running

    rclpy.init()
    node = rclpy.create_node('teleop_keyboard')

    ro    = rcl_interfaces.msg.ParameterDescriptor(read_only=True)
    speed = node.declare_parameter('speed', 0.5, ro).value
    turn  = node.declare_parameter('turn',  1.0, ro).value

    pub = node.create_publisher(geometry_msgs.msg.Twist, 'cmd_vel', 10)

    spinner = threading.Thread(target=rclpy.spin, args=(node,))
    spinner.start()

    hold_thread = threading.Thread(target=hold_loop, daemon=True)
    hold_thread.start()

    print(msg)
    print(f'Velocidades:\tlinear {speed:.2f} m/s   angular {turn:.2f} rad/s\n')

    listener = keyboard.Listener(
        on_press=on_press,
        on_release=on_release,
        suppress=False
    )
    listener.start()
    listener.join()

    running = False
    publish_twist(0.0, 0.0)
    rclpy.shutdown()
    spinner.join()
    print('\nEncerrando teleop.')


if __name__ == '__main__':
    main()