# The balance sheet

Made by `lune run balance_sheet` from the game's own rules and numbers. Do not edit: run it again.

How to read it. **Set-up** is what you must do before the punch is thrown (hold the button, build speed, or land
the hits before it). **Startup** is from the throw to when it can hit. **Whole swing** is how long the throw
commits you if it hits. **Slides** is how far the launch carries someone along the floor if they do nothing.
**Attacker acts first by** is counted from the hit: positive means whoever landed it moves first.

A string hit can follow the one before after 0.37 s. Knocks fade by 60 studs/s every second.
The arena starts 97 studs in radius and shrinks to 18; a fighter is out 60 studs past its edge or on falling off it.

## Brawler (the Boxer kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.12 | 0.37 | 0.63 | - | - | 0.63 | +0.38 | 1.00 x 1.00 | 8 |
| String's last hit | land three hits first | 1.11 | 0.22 | 0.67 | 0.30 | 80 | 53 | 0.83 | -0.15 | 1.00 x 1.00 | 25 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.15 | 0.44 | 0.30 | 65 | 35 | 0.59 | +0.01 | 1.00 x 1.00 | 24 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.15 | 0.44 | 0.30 | 72 | 43 | 0.70 | +0.01 | 1.00 x 1.00 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.15 | 0.44 | 0.30 | 79 | 52 | 0.81 | +0.01 | 1.00 x 1.00 | 30 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.15 | 0.44 | 0.30 | 90 | 68 | 0.90 | +0.01 | 1.00 x 1.00 | 35 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 66 | 36 | 0.60 | - | 1.00 x 1.00 | 30 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 86 | 61 | 0.90 | - | 1.00 x 1.00 | 30 |

## Inferno (the Inferno kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.12 | 0.37 | 0.63 | - | - | 0.63 | +0.38 | 1.00 x 1.10 | 8 |
| String's last hit | land three hits first | 1.11 | 0.23 | 0.68 | 0.30 | 86 | 62 | 0.90 | -0.15 | 1.00 x 1.10 | 25 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.15 | 0.44 | 0.30 | 70 | 41 | 0.67 | +0.01 | 1.00 x 1.10 | 24 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.15 | 0.44 | 0.30 | 77 | 50 | 0.79 | +0.01 | 1.00 x 1.10 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.15 | 0.44 | 0.30 | 85 | 60 | 0.90 | +0.01 | 1.00 x 1.10 | 30 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.15 | 0.44 | 0.30 | 95 | 75 | 0.90 | +0.01 | 1.00 x 1.10 | 35 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 71 | 42 | 0.68 | - | 1.00 x 1.10 | 30 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 92 | 70 | 0.90 | - | 1.00 x 1.10 | 30 |

## Frost (the Frost kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.13 | 0.40 | 0.72 | - | - | 0.72 | +0.46 | 1.00 x 1.00 | 10 |
| String's last hit | land three hits first | 1.20 | 0.24 | 0.73 | 0.34 | 76 | 48 | 0.77 | -0.14 | 1.00 x 1.00 | 32 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.17 | 0.48 | 0.34 | 62 | 32 | 0.53 | +0.03 | 1.00 x 1.00 | 31 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.34 | 68 | 39 | 0.64 | +0.03 | 1.00 x 1.00 | 35 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.34 | 75 | 47 | 0.75 | +0.03 | 1.00 x 1.00 | 39 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.34 | 86 | 61 | 0.90 | +0.03 | 1.00 x 1.00 | 46 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.46 | 63 | 33 | 0.54 | - | 1.00 x 1.00 | 39 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.46 | 81 | 55 | 0.85 | - | 1.00 x 1.00 | 39 |

## Tempest (the Tempest kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.10 | 0.32 | 0.57 | - | - | 0.57 | +0.34 | 1.00 x 1.00 | 7 |
| String's last hit | land three hits first | 0.96 | 0.18 | 0.57 | 0.27 | 76 | 48 | 0.77 | -0.13 | 1.00 x 1.00 | 21 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.12 | 0.38 | 0.27 | 62 | 32 | 0.53 | +0.01 | 1.00 x 1.00 | 20 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.12 | 0.38 | 0.27 | 68 | 39 | 0.64 | +0.01 | 1.00 x 1.00 | 23 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.12 | 0.38 | 0.27 | 75 | 47 | 0.75 | +0.01 | 1.00 x 1.00 | 26 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.12 | 0.38 | 0.27 | 86 | 61 | 0.90 | +0.01 | 1.00 x 1.00 | 30 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.36 | 63 | 33 | 0.54 | - | 1.00 x 1.00 | 26 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.36 | 81 | 55 | 0.85 | - | 1.00 x 1.00 | 26 |

## Trickster (the Trickster kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.10 | 0.32 | 0.63 | - | - | 0.63 | +0.42 | 1.00 x 0.95 | 7 |
| String's last hit | land three hits first | 0.95 | 0.19 | 0.56 | 0.30 | 74 | 46 | 0.73 | -0.08 | 1.00 x 0.95 | 22 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.13 | 0.38 | 0.30 | 60 | 30 | 0.51 | +0.05 | 1.00 x 0.95 | 22 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.13 | 0.38 | 0.30 | 67 | 37 | 0.61 | +0.05 | 1.00 x 0.95 | 24 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.13 | 0.38 | 0.30 | 73 | 44 | 0.71 | +0.05 | 1.00 x 0.95 | 27 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.13 | 0.38 | 0.30 | 83 | 58 | 0.89 | +0.05 | 1.00 x 0.95 | 32 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 61 | 31 | 0.52 | - | 1.00 x 0.95 | 27 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 79 | 52 | 0.82 | - | 1.00 x 0.95 | 27 |

## Beast (the Beast kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.34 | 0.63 | - | - | 0.63 | +0.40 | 0.90 x 1.30 | 9 |
| String's last hit | land three hits first | 1.02 | 0.20 | 0.61 | 0.30 | 80 | 53 | 0.83 | -0.11 | 0.90 x 1.30 | 28 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.14 | 0.41 | 0.30 | 65 | 35 | 0.59 | +0.03 | 0.90 x 1.30 | 26 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.14 | 0.41 | 0.30 | 72 | 43 | 0.70 | +0.03 | 0.90 x 1.30 | 30 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.14 | 0.41 | 0.30 | 79 | 52 | 0.81 | +0.03 | 0.90 x 1.30 | 33 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.14 | 0.41 | 0.30 | 90 | 68 | 0.90 | +0.03 | 0.90 x 1.30 | 38 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 66 | 36 | 0.60 | - | 0.90 x 1.30 | 33 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 86 | 61 | 0.90 | - | 0.90 x 1.30 | 33 |

## Dragon (the Dragon kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.14 | 0.41 | 0.63 | - | - | 0.63 | +0.36 | 1.15 x 1.00 | 8 |
| String's last hit | land three hits first | 1.22 | 0.25 | 0.74 | 0.30 | 84 | 59 | 0.90 | -0.19 | 1.15 x 1.00 | 25 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.17 | 0.48 | 0.30 | 69 | 39 | 0.64 | -0.01 | 1.15 x 1.00 | 24 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.30 | 76 | 48 | 0.76 | -0.01 | 1.15 x 1.00 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.30 | 83 | 57 | 0.88 | -0.01 | 1.15 x 1.00 | 30 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.30 | 94 | 74 | 0.90 | -0.01 | 1.15 x 1.00 | 35 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 69 | 40 | 0.65 | - | 1.15 x 1.00 | 30 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.40 | 90 | 67 | 0.90 | - | 1.15 x 1.00 | 30 |

## Bruiser (the Bruiser kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.16 | 0.45 | 0.72 | - | - | 0.72 | +0.43 | 1.15 x 1.20 | 11 |
| String's last hit | land three hits first | 1.35 | 0.29 | 0.83 | 0.34 | 92 | 71 | 0.90 | -0.19 | 1.15 x 1.20 | 34 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.20 | 0.54 | 0.34 | 75 | 47 | 0.75 | +0.01 | 1.15 x 1.20 | 32 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.20 | 0.54 | 0.34 | 83 | 57 | 0.88 | +0.01 | 1.15 x 1.20 | 36 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.20 | 0.54 | 0.34 | 91 | 68 | 0.90 | +0.01 | 1.15 x 1.20 | 40 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.20 | 0.54 | 0.34 | 95 | 75 | 0.90 | +0.01 | 1.15 x 1.20 | 47 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.46 | 76 | 48 | 0.76 | - | 1.15 x 1.20 | 40 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.46 | 95 | 75 | 0.90 | - | 1.15 x 1.20 | 40 |

## Sniper (no kit wears this class today)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.13 | 0.40 | 0.57 | - | - | 0.57 | +0.30 | 1.29 x 1.00 | 6 |
| String's last hit | land three hits first | 1.20 | 0.24 | 0.73 | 0.27 | 68 | 39 | 0.63 | -0.22 | 1.29 x 1.00 | 20 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.17 | 0.48 | 0.27 | 55 | 26 | 0.42 | -0.04 | 1.29 x 1.00 | 19 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.27 | 61 | 31 | 0.52 | -0.04 | 1.29 x 1.00 | 22 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.27 | 67 | 37 | 0.62 | -0.04 | 1.29 x 1.00 | 24 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.17 | 0.48 | 0.27 | 76 | 49 | 0.78 | -0.04 | 1.29 x 1.00 | 28 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.36 | 56 | 26 | 0.43 | - | 1.29 x 1.00 | 24 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.36 | 73 | 44 | 0.71 | - | 1.29 x 1.00 | 24 |

## Slayer (no kit wears this class today)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.20 | 0.55 | 0.54 | - | - | 0.54 | +0.19 | 1.10 x 1.00 | 5 |
| String's last hit | land three hits first | 1.65 | 0.36 | 1.01 | 0.26 | 70 | 41 | 0.67 | -0.40 | 1.10 x 1.00 | 16 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.25 | 0.65 | 0.26 | 57 | 27 | 0.45 | -0.15 | 1.10 x 1.00 | 16 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.25 | 0.65 | 0.26 | 63 | 33 | 0.55 | -0.15 | 1.10 x 1.00 | 18 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.25 | 0.65 | 0.26 | 69 | 40 | 0.65 | -0.15 | 1.10 x 1.00 | 20 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.25 | 0.65 | 0.26 | 79 | 52 | 0.81 | -0.15 | 1.10 x 1.00 | 23 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.34 | 58 | 28 | 0.46 | - | 1.10 x 1.00 | 20 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.34 | 75 | 47 | 0.75 | - | 1.10 x 1.00 | 20 |

## Berserker (no kit wears this class today)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.18 | 0.51 | 0.79 | - | - | 0.79 | +0.46 | 1.20 x 1.25 | 12 |
| String's last hit | land three hits first | 1.53 | 0.33 | 0.94 | 0.38 | 95 | 75 | 0.90 | -0.24 | 1.20 x 1.25 | 38 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.22 | 0.60 | 0.38 | 78 | 51 | 0.80 | -0.01 | 1.20 x 1.25 | 36 |
| Running punch at 60 | tap M1 while that fast | 1.11 | 0.22 | 0.60 | 0.38 | 86 | 62 | 0.90 | -0.01 | 1.20 x 1.25 | 40 |
| Running punch at 75 | tap M1 while that fast | 1.11 | 0.22 | 0.60 | 0.38 | 94 | 74 | 0.90 | -0.01 | 1.20 x 1.25 | 45 |
| Running punch at 100 | tap M1 while that fast | 1.11 | 0.22 | 0.60 | 0.38 | 95 | 75 | 0.90 | -0.01 | 1.20 x 1.25 | 52 |
| Dash punch, slowest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.50 | 79 | 52 | 0.82 | - | 1.20 x 1.25 | 45 |
| Dash punch, fastest dash | Shift while a punch winds up (spends the dash), or M1 during a dash | - | - | - | 0.50 | 95 | 75 | 0.90 | - | 1.20 x 1.25 | 45 |

## The uppercut (Space while a standing punch winds up)

Its cooldown is 2.50 s and it is held to the M1 family's ceiling of 95. A target frozen by the Frost kit takes 1.25 times the launch and the lift of the next hit, the launch never above 110. Stagger multiplies launches by 1.00 at most. A body carries at most 120 of knock, however many hits add to it.

| Class | Launch | Lift | Slides | On a frozen target | Startup s |
| --- | --- | --- | --- | --- | --- |
| Brawler | 67 | 100 | 37 | 84 | 0.14 |
| Inferno | 72 | 108 | 43 | 90 | 0.14 |
| Frost | 64 | 95 | 34 | 80 | 0.15 |
| Tempest | 64 | 95 | 34 | 80 | 0.11 |
| Trickster | 62 | 92 | 32 | 77 | 0.12 |
| Beast | 67 | 100 | 37 | 84 | 0.13 |
| Dragon | 70 | 105 | 41 | 88 | 0.16 |
| Bruiser | 77 | 115 | 49 | 96 | 0.18 |

## How long a slam locks the slammer

A light or medium slam: 0.40 s. A heavy slam: 0.50 s. (Config/CombatConfig sets them to 0.40 and 0.50.)

## The cancel routes

A landed punch may be cut by: Dash, Jump, Skill. Each still costs that move's own cooldown (dash 1.80 s, jump 0.35 s and only from the floor, each kit skill its own), and only a kit skill skips the punch's cooldown.

| Punch landed | Victim stunned s | Attacker free after s | With a cancel s | Gained s | Knock left, no cancel | Knock left, cancel | With the strongest skill, no cancel | With the strongest skill, cancel |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | 0.63 | 0.25 | 0.00 | +0.25 | - | - | 105 | 105 |
| String's last hit | 0.30 | 0.45 | 0.00 | +0.45 | 53 | 80 | 120 | 120 |
| Running punch at 45 | 0.30 | 0.29 | 0.00 | +0.29 | 48 | 65 | 120 | 120 |
| Running punch at 60 | 0.30 | 0.29 | 0.00 | +0.29 | 55 | 72 | 120 | 120 |
| Running punch at 75 | 0.30 | 0.29 | 0.00 | +0.29 | 61 | 79 | 120 | 120 |
| Running punch at 100 | 0.30 | 0.29 | 0.00 | +0.29 | 73 | 90 | 120 | 120 |

The strongest kit skill worn today launches 105 (the skills' ceiling is 110); the stacking limit is 120, so no route carries a body faster than that.

A kit skill may cut a standing dash (0.20 s of flight) from 0.10 s in, where it used to wait 0.45 s for the flight and its recovery: 0.35 s sooner.

| Kit | Key | Skill | Its own cooldown s | Launch |
| --- | --- | --- | --- | --- |
| Boxer | R | Barrage | 6.00 | 55 |
| Boxer | T | GutPunch | 7.00 | 95 |
| Tempest | R | Twister | 9.00 | 80 |
| Tempest | T | GaleStep | 6.00 | - |
| Bruiser | R | Quake | 9.00 | 70 |
| Bruiser | T | Tackle | 8.00 | 85 |
| Inferno | R | Fireball | 7.00 | 85 |
| Inferno | T | Combust | 7.00 | 80 |
| Frost | R | IceWall | 8.00 | 25 |
| Frost | T | FrostDash | 8.00 | - |
| Trickster | R | Feint | 8.00 | 75 |
| Trickster | T | FlipTrap | 6.00 | 55 |
| Beast | R | Maul | 7.00 | 105 |
| Beast | T | BeastLeap | 7.00 | 45 |
| Dragon | R | DragonBreath | 9.00 | - |
| Dragon | T | Wingbeat | 8.00 | - |

## The kits' skills, as set

| Kit | Key | Skill | Its numbers |
| --- | --- | --- | --- |
| Boxer | R | Barrage | BeatSeconds 0.12, Beats 6, Cooldown 6, DragPush 10, ExitRecovery 0.20, Gain 2, HalfWidth 2.50, Hitstun 0.18, LastHitstun 0.30, LastLaunch 85, LastReachExtra 3, LastStagger 12, LastUp 20, Length 12, Recovery 0.22, Stagger 5, Startup 0.20, Tall 6 |
| Boxer | T | GutPunch | Contact 6.50, Cooldown 7, Gain 16, Hitstun 0.35, Launch 65, MaxSeconds 0.50, Recovery 0.26, Speed 75, Stagger 25, Startup 0.15 |
| Tempest | R | Twister | Ahead 4, Cooldown 9, Every 0.15, Gain 2, Hitstun 0.20, LastHitstun 0.30, LastLaunch 80, LastStagger 15, LastUp 55, MaxHits 6, Pull 30, Radius 5, Recovery 0.25, Seconds 1.20, Speed 22, Stagger 4, Startup 0.25, Tall 7 |
| Tempest | T | GaleStep | Cooldown 6, Distance 22, Gain 8, Hitstun 0.25, Pull 50, Radius 9, Recovery 0.18, Seconds 0.08, Stagger 8, Startup 0.10, Tall 6 |
| Bruiser | R | Quake | Centre 4, Cooldown 9, Gain 20, Hitstun 0.35, Launch 80, Radius 16, Recovery 0.40, Spread 0.40, Stagger 28, Startup 0.40, Tall 4, Up 50 |
| Bruiser | T | Tackle | ArmorSeconds 0.75, ArmorShare 0.20, CarryEvery 0.10, Contact 5, Cooldown 8, Gain 16, Hitstun 0.35, Launch 70, Recovery 0.26, Seconds 0.60, Speed 75, Stagger 22, Startup 0.12, Turn 0.35, Up 20 |
| Inferno | R | Fireball | Blast 9, Cooldown 7, Gain 18, Hitstun 0.30, Launch 85, Radius 3, Range 40, Recovery 0.28, Speed 85, Stagger 22, Startup 0.22, Tall 6, Up 35 |
| Inferno | T | Combust | Cooldown 7, ExitRun 1.60, FovPerSpeed 0.06, From 50, Gain 8, Hitstun 0.25, Launch 45, Lift 15, Radius 4, Recovery 0.20, Seconds 0.42, ShoveLeast 0.70, ShoveMost 1.30, ShoveRef 95, Stagger 12, Startup 0.08, SteerDegrees 90, Tall 5, To 140 |
| Frost | R | IceWall | BurstFrom 4, BurstHalfWidth 7, BurstTo 12, Cooldown 8, Gain 16, HalfWidth 2.50, Hitstun 0.40, Launch 80, Range 26, Recovery 0.35, Speed 70, SpikeSeconds 1.50, Stagger 25, Startup 0.30, Tall 6, Up 50 |
| Frost | T | FrostDash | Cooldown 8, FreezeSeconds 1, Gain 8, Radius 6, Recovery 0.12, Seconds 0.36, ShatterBonus 1.25, Speed 110, Startup 0.06, Tall 6, Turn 0.15 |
| Trickster | R | Feint | Behind 3, Cooldown 8, Degrees 70, Gain 20, Hitstun 0.35, Launch 85, Punish 0.08, Reach 18, Recovery 0.35, Stagger 25, Startup 0.12, Tall 6, Up 20, Window 0.30 |
| Trickster | T | FlipTrap | Cooldown 6, DodgeFrom 0.09, DodgeSeconds 0.15, FovPerSpeed 0, From 135, Fuse 0.45, Gain 3, Hitstun 0.15, LastHitstun 0.30, LastLaunch 55, LastStagger 12, LastUp 25, PopSeconds 0.15, Pops 3, Radius 8, Recovery 0.15, Seconds 0.22, Stagger 5, Startup 0.05, Tall 5, To 10 |
| Beast | R | Maul | Behind 3.50, Cooldown 7, Degrees 75, DragLift 8, DragPush 52, Gain 4, Hitstun 0.20, LastHitstun 0.35, LastLaunch 95, LastReach 11, LastStagger 22, LastUp 35, LungeSeconds 0.55, LungeSpeed 60, RakeSeconds 0.13, Rakes 4, Range 8, Recovery 0.30, Stagger 6, Startup 0.12, Tall 6 |
| Beast | T | BeastLeap | CarryCatchUp 8, CarryEvery 0.03, CarryGap 3.50, Contact 5, Cooldown 7, Count 3, Every 0.13, FovPerSpeed 0.04, Gain 14, Hitstun 0.35, Launch 50, Lift 10, Low 30, Peak 148, Recovery 0.22, SkidSeconds 0.27, Stagger 20, Startup 0.10 |
| Dragon | R | DragonBreath | Cooldown 9, EndWidth 9, Every 0.10, Gain 2, Hitstun 0.12, LastHitstun 0.30, LastLaunch 75, LastReach 40, LastStagger 15, LastUp 20, Length 24, MaxTicks 8, MouthWidth 2, Push 40, Recovery 0.30, Seconds 0.80, Stagger 3, Startup 0.35, Tall 6 |
| Dragon | T | Wingbeat | Cooldown 8, FovPerSpeed 0.05, From 90, Gain 6, GravityShare 0.33, Hitstun 0.20, Launch 40, Radius 9, Recovery 0.20, Rise 4, Seconds 0.70, Stagger 8, Startup 0.10, SteerDegrees 45, Tall 6, To 25 |

Set but worn by no kit today: AirShot, ArrowRain, BlinkCut, Chop, PowerArrow, Slash, Spin.

