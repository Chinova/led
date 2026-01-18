#!/usr/bin/env python3
"""
RGB LED Strip Controller for Raspberry Pi
Uses pigpio for hardware PWM on GPIO pins 17, 27, 22
Designed for common anode LED strips (inverted PWM logic)
"""

import sys
import argparse

try:
    import pigpio
except ImportError:
    print("Error: pigpio nicht installiert.")
    print("Installation: sudo apt install pigpio python3-pigpio")
    print("Daemon starten: sudo pigpiod")
    sys.exit(1)

# GPIO Pin Configuration
PIN_RED = 17
PIN_GREEN = 27
PIN_BLUE = 22

# PWM Configuration
PWM_FREQUENCY = 1000  # Hz
PWM_RANGE = 255

# Predefined colors (RGB values 0-255)
COLORS = {
    'red': (255, 0, 0),
    'green': (0, 255, 0),
    'blue': (0, 0, 255),
    'white': (255, 255, 255),
    'yellow': (255, 255, 0),
    'cyan': (0, 255, 255),
    'magenta': (255, 0, 255),
    'orange': (255, 165, 0),
    'purple': (128, 0, 128),
    'pink': (255, 192, 203),
}

# Global state file for brightness persistence
STATE_FILE = '/tmp/led_state'


class LEDController:
    def __init__(self):
        self.pi = pigpio.pi()
        if not self.pi.connected:
            print("Error: Kann nicht mit pigpio-Daemon verbinden.")
            print("Starte den Daemon mit: sudo pigpiod")
            sys.exit(1)

        # Set PWM frequency for all pins
        for pin in [PIN_RED, PIN_GREEN, PIN_BLUE]:
            self.pi.set_PWM_frequency(pin, PWM_FREQUENCY)
            self.pi.set_PWM_range(pin, PWM_RANGE)

        self.brightness = self._load_brightness()

    def _load_brightness(self):
        """Load brightness from state file or return default."""
        try:
            with open(STATE_FILE, 'r') as f:
                return int(f.read().strip())
        except (FileNotFoundError, ValueError):
            return 100

    def _save_brightness(self):
        """Save brightness to state file."""
        try:
            with open(STATE_FILE, 'w') as f:
                f.write(str(self.brightness))
        except IOError:
            pass

    def _invert_pwm(self, value):
        """Invert PWM value for common anode LED strips.
        Common anode: 255 = off, 0 = full brightness
        """
        return PWM_RANGE - value

    def _apply_brightness(self, value):
        """Apply brightness percentage to a color value."""
        return int(value * self.brightness / 100)

    def set_color(self, r, g, b):
        """Set RGB color with current brightness."""
        # Apply brightness
        r = self._apply_brightness(r)
        g = self._apply_brightness(g)
        b = self._apply_brightness(b)

        # Invert for common anode and set PWM
        self.pi.set_PWM_dutycycle(PIN_RED, self._invert_pwm(r))
        self.pi.set_PWM_dutycycle(PIN_GREEN, self._invert_pwm(g))
        self.pi.set_PWM_dutycycle(PIN_BLUE, self._invert_pwm(b))

    def set_brightness(self, percent):
        """Set brightness (0-100%)."""
        self.brightness = max(0, min(100, percent))
        self._save_brightness()
        print(f"Helligkeit: {self.brightness}%")

    def on(self):
        """Turn LED on (white at current brightness)."""
        self.set_color(255, 255, 255)
        print("LED an (weiß)")

    def off(self):
        """Turn LED off."""
        # For common anode: 255 = off
        self.pi.set_PWM_dutycycle(PIN_RED, PWM_RANGE)
        self.pi.set_PWM_dutycycle(PIN_GREEN, PWM_RANGE)
        self.pi.set_PWM_dutycycle(PIN_BLUE, PWM_RANGE)
        print("LED aus")

    def cleanup(self):
        """Clean up GPIO."""
        self.pi.stop()


def main():
    parser = argparse.ArgumentParser(
        description='RGB LED Strip Controller für Raspberry Pi',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Beispiele:
  %(prog)s on                    # LED einschalten (weiß)
  %(prog)s off                   # LED ausschalten
  %(prog)s red                   # Rot
  %(prog)s color 255 100 50      # Benutzerdefinierte Farbe
  %(prog)s brightness 50         # Helligkeit auf 50%%

Verfügbare Farben: ''' + ', '.join(COLORS.keys())
    )

    subparsers = parser.add_subparsers(dest='command', help='Befehl')

    # On command
    subparsers.add_parser('on', help='LED einschalten (weiß)')

    # Off command
    subparsers.add_parser('off', help='LED ausschalten')

    # Color command
    color_parser = subparsers.add_parser('color', help='RGB-Farbe setzen')
    color_parser.add_argument('r', type=int, help='Rot (0-255)')
    color_parser.add_argument('g', type=int, help='Grün (0-255)')
    color_parser.add_argument('b', type=int, help='Blau (0-255)')

    # Brightness command
    bright_parser = subparsers.add_parser('brightness', help='Helligkeit setzen')
    bright_parser.add_argument('percent', type=int, help='Helligkeit (0-100)')

    # Predefined color commands
    for color_name in COLORS.keys():
        subparsers.add_parser(color_name, help=f'Farbe: {color_name}')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    led = LEDController()

    try:
        if args.command == 'on':
            led.on()
        elif args.command == 'off':
            led.off()
        elif args.command == 'color':
            r = max(0, min(255, args.r))
            g = max(0, min(255, args.g))
            b = max(0, min(255, args.b))
            led.set_color(r, g, b)
            print(f"Farbe: RGB({r}, {g}, {b})")
        elif args.command == 'brightness':
            led.set_brightness(args.percent)
        elif args.command in COLORS:
            r, g, b = COLORS[args.command]
            led.set_color(r, g, b)
            print(f"Farbe: {args.command}")
        else:
            parser.print_help()
    finally:
        led.cleanup()


if __name__ == '__main__':
    main()
