# phone · v1 (12 Nov 2026)

Generic flagship 6.1" smartphone with an active AVITOR mobile control interface displayed on an edge-to-edge OLED screen.
Form factor modeled on modern precision titanium rail chassis designs (iPhone 15/16 Pro class). Features front glass with subtle Dynamic Island pill, triple rear camera plateau with sapphire optics and true-tone flash, tactile side buttons (Action button, Volume up/down, Lock/Power), USB-C port, and stereo acoustic ports.

Build: `cd /tmp && /Users/devwaghela/bpyenv/bin/python assets/standard/phone/build.py`

## Dimensions (metres in the file)
| part | size | source |
|---|---|---|
| chassis frame | 71.6 x 7.80 x 147.6 mm (W x D x H) | Apple Device Technical Guidelines (iPhone 15 Pro: 70.6 x 8.25 x 146.6 mm; iPhone 16: 71.6 x 7.80 x 147.6 mm) |
| corner radius | R = 9.0 mm smooth quadrant | Contemporary smartphone industrial ID corner curvature |
| front glass | 70.6 x 0.80 x 146.6 mm, 0.4 mm chamfer | Laminated ultra-low roughness front glass |
| active display | 67.0 x 142.0 mm, 1.8 mm uniform black border | Modern narrow-bezel OLED matrix |
| camera island | 33.0 x 33.0 x 2.0 mm raised plateau | Standard multi-lens camera module housing |
| camera lenses | 3x Ø12.4 mm (R = 6.2 mm), 1.8 mm proud | Stainless steel ring bezels with AR coated sapphire glass |
| side buttons | 0.6 x 1.8 mm projection, 8–16 mm length | Tactile metal push-buttons (Power, Volume +/-, Action) |
| USB-C port | 8.2 x 2.6 mm pill cutout with centre tongue | Universal USB Type-C connector specification (IEC 62680-1-3) |

Bounds: 0.1716 x 0.0116 x 0.1476 m (across dual variant layout). Single unit: 0.0716 x 0.0116 x 0.1476 m.

## Variants
- `STD_phone__titanium_dark`: Space Black / Dark Titanium PVD rail frame (`#232426`, rough 0.28, metal 0.95), frosted dark rear glass (`#18191B`), dark camera plateau.
- `STD_phone__titanium_light`: Natural Silver / bead-blasted titanium rail frame (`#C8CACD`, rough 0.30, metal 0.92), pearl frosted ceramic rear glass (`#ECECE8`), chrome lens bezels.

## Screen Interface (AVITOR App)
- **Top Status Bar:** Time "09:41", Battery "98%", Dynamic Island pill with selfie optic.
- **Header:** "AVITOR HOME" / "Living Room".
- **Primary Climate Card:** Big setpoint "22.0°", "COOLING ACTIVE • 24° OUTSIDE", Energy efficiency readout "COP 4.8 • 0.72 kW DRAW".
- **Domestic Hot Water Card:** "DOMESTIC HOT WATER", "55°C", "300 L READY".
- **Mode Bar:** Quick-action pills ("MODE", "BOOST", "ECO").
- **Navigation:** Home indicator bar.

## Origin, orientation, ports
- **Origin:** Bottom-centre `(0, 0, 0)` per variant.
- **Front:** Active screen faces `-Y` towards the camera. Back camera plateau faces `+Y`.
- Handheld, tabletop, or wall-dock prop.

## Materials
- Frame: `phone_dark_frame` / `phone_light_frame` (PVD metal)
- Rear back: `phone_dark_back` / `phone_light_back` (frosted glass)
- Screen glass: `phone_front_glass` (glossy black glass, rough 0.03, coat 1.0)
- Display emissives: `phone_ui_cyan` (setpoint), `phone_ui_orange` (hot water), `phone_ui_green` (eco), `phone_ui_white` / `phone_ui_dim`

## Stats
- Triangles: ~14k triangles per variant (~28k total across both variants). Budget: 20k per prop.

## Sources
- Apple Accessory Design Guidelines for Apple Devices (iPhone 15 Pro / 16 Pro dimensions and port placements) — https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf
- IEC 62680-1-3: Universal Serial Bus Interfaces for data and power - Type-C Cable and Connector Specification.

