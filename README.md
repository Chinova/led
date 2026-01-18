# RGB LED Strip Controller für Raspberry Pi

Einfache Kommandozeilen-Steuerung für einen 4-poligen RGB-LED-Streifen via Raspberry Pi GPIO-Pins mit PWM.

## Hardware-Anforderungen

### Benötigte Komponenten
- Raspberry Pi (beliebiges Modell mit GPIO)
- 4-poliger RGB-LED-Streifen (gemeinsame Anode oder Kathode)
- 3x N-Kanal MOSFETs (z.B. IRLZ44N) oder NPN-Transistoren (z.B. TIP120)
- 3x Widerstände (1kΩ für Gate/Basis)
- Externes Netzteil (12V für die meisten RGB-Streifen)

### Verkabelung

```
Raspberry Pi          MOSFET/Transistor       LED-Streifen
─────────────────────────────────────────────────────────
GPIO 17 ──[1kΩ]──── Gate/Basis ─── Drain ──── R (Rot)
GPIO 27 ──[1kΩ]──── Gate/Basis ─── Drain ──── G (Grün)
GPIO 22 ──[1kΩ]──── Gate/Basis ─── Drain ──── B (Blau)
GND ─────────────── Source ─────────────────── GND (Netzteil)
                                    +12V ───── + (Anode)
```

**Hinweis:** Das Script ist für **gemeinsame Anode** konfiguriert (PWM-Logik invertiert).

## Installation

### 1. pigpio installieren

```bash
sudo apt update
sudo apt install pigpio python3-pigpio
```

### 2. pigpio-Daemon starten

```bash
sudo pigpiod
```

Optional: Daemon beim Systemstart automatisch starten:

```bash
sudo systemctl enable pigpiod
sudo systemctl start pigpiod
```

### 3. Script herunterladen

```bash
git clone git@github.com:Chinova/led.git
cd led
chmod +x led.py
```

## Verwendung

### Basis-Befehle

```bash
# LED einschalten (weiß, aktuelle Helligkeit)
./led.py on

# LED ausschalten
./led.py off

# Helligkeit setzen (0-100%)
./led.py brightness 50

# Benutzerdefinierte RGB-Farbe (Werte 0-255)
./led.py color 255 100 50
```

### Vordefinierte Farben

```bash
./led.py red
./led.py green
./led.py blue
./led.py white
./led.py yellow
./led.py cyan
./led.py magenta
./led.py orange
./led.py purple
./led.py pink
```

### Beispiele

```bash
# Rotes Licht mit 30% Helligkeit
./led.py brightness 30
./led.py red

# Warmes Orange für Abendbeleuchtung
./led.py color 255 165 0
./led.py brightness 20

# Volle Helligkeit, Cyan
./led.py brightness 100
./led.py cyan
```

## Features

- Hardware-PWM für flimmerfreie Beleuchtung (1000 Hz)
- Persistente Helligkeitsspeicherung zwischen Aufrufen
- Automatische Invertierung für gemeinsame Anode LED-Streifen
- 10 vordefinierte Farben
- Beliebige RGB-Farben (0-255 pro Kanal)

## Technische Details

- **Bibliothek:** pigpio (bessere PWM-Qualität als RPi.GPIO)
- **PWM-Frequenz:** 1000 Hz
- **GPIO-Pins:** 17 (Rot), 27 (Grün), 22 (Blau)
- **Python:** 3.x

## Troubleshooting

### "Error: Kann nicht mit pigpio-Daemon verbinden"

Starte den Daemon:
```bash
sudo pigpiod
```

### "Error: pigpio nicht installiert"

Installiere die Bibliothek:
```bash
sudo apt install pigpio python3-pigpio
```

### LEDs leuchten nicht

1. Überprüfe die Verkabelung
2. Teste die GPIO-Pins: `gpio readall` (falls installiert)
3. Überprüfe das externe Netzteil (12V)
4. Stelle sicher, dass die MOSFETs korrekt orientiert sind

### LEDs haben falsche Farben

Das Script ist für gemeinsame Anode konfiguriert. Für gemeinsame Kathode, ändere die `_invert_pwm()` Methode in `led.py`:

```python
def _invert_pwm(self, value):
    return value  # Keine Invertierung für gemeinsame Kathode
```

## Lizenz

MIT License - Frei verwendbar
