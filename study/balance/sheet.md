# The balance sheet

Made by `lune run balance_sheet` from the game's own rules and numbers. Do not edit: run it again.

How to read it. **Set-up** is what you must do before the punch is thrown (hold the button, build speed, or land
the hits before it). **Startup** is from the throw to when it can hit. **Whole swing** is how long the throw
commits you if it hits. **Slides** is how far the launch carries someone along the floor if they do nothing.
**Attacker acts first by** is counted from the hit: positive means whoever landed it moves first.

A string hit can follow the one before after 0.31 s. Knocks fade by 60 studs/s every second.
The arena starts 97 studs in radius and shrinks to 18; a fighter is out 60 studs past its edge or on falling off it.

## Brawler (the Boxer kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.10 | 0.31 | 0.55 | - | - | 0.55 | +0.34 | 1.00 x 1.00 | 8 |
| String's last hit | land three hits first | 0.93 | 0.18 | 0.53 | 0.30 | 70 | 41 | 0.73 | -0.05 | 1.00 x 1.00 | 25 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.10 | 0.39 | 0.30 | 57 | 27 | 0.52 | +0.01 | 1.00 x 1.00 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.10 | 0.39 | 0.30 | 64 | 34 | 0.63 | +0.01 | 1.00 x 1.00 | 30 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.10 | 0.39 | 0.30 | 75 | 47 | 0.82 | +0.01 | 1.00 x 1.00 | 35 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.12 | 0.41 | 0.25 | 50 | 21 | 0.41 | -0.04 | 1.00 x 1.00 | 15 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.12 | 0.41 | 0.25 | 50 | 21 | 0.41 | -0.04 | 1.00 x 1.00 | 15 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.12 | 0.48 | 0.30 | 62 | 33 | 0.61 | -0.07 | 1.07 x 1.07 | 22 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.12 | 0.48 | 0.30 | 62 | 33 | 0.61 | -0.07 | 1.07 x 1.07 | 22 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.12 | 0.56 | 0.35 | 75 | 47 | 0.82 | -0.09 | 1.30 x 1.15 | 28 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.12 | 0.56 | 0.35 | 75 | 47 | 0.82 | -0.09 | 1.30 x 1.15 | 28 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 59 | 29 | 0.55 | - | 1.00 x 1.00 | 30 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 78 | 51 | 0.88 | - | 1.00 x 1.00 | 30 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 90 | 68 | 0.90 | - | 1.00 x 1.00 | 50 |

## Inferno (the Inferno kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.10 | 0.31 | 0.55 | - | - | 0.55 | +0.34 | 1.00 x 1.10 | 8 |
| String's last hit | land three hits first | 0.93 | 0.23 | 0.58 | 0.30 | 75 | 47 | 0.82 | -0.05 | 1.00 x 1.10 | 25 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.10 | 0.39 | 0.30 | 61 | 31 | 0.59 | +0.01 | 1.00 x 1.10 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.10 | 0.39 | 0.30 | 69 | 39 | 0.71 | +0.01 | 1.00 x 1.10 | 30 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.10 | 0.39 | 0.30 | 81 | 54 | 0.90 | +0.01 | 1.00 x 1.10 | 35 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.12 | 0.41 | 0.25 | 54 | 25 | 0.47 | -0.04 | 1.00 x 1.10 | 15 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.12 | 0.41 | 0.25 | 54 | 25 | 0.47 | -0.04 | 1.00 x 1.10 | 15 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.12 | 0.48 | 0.30 | 67 | 38 | 0.69 | -0.07 | 1.07 x 1.18 | 22 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.12 | 0.48 | 0.30 | 67 | 38 | 0.69 | -0.07 | 1.07 x 1.18 | 22 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.12 | 0.56 | 0.35 | 81 | 54 | 0.90 | -0.09 | 1.30 x 1.26 | 28 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.12 | 0.56 | 0.35 | 81 | 54 | 0.90 | -0.09 | 1.30 x 1.26 | 28 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 63 | 34 | 0.62 | - | 1.00 x 1.10 | 30 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 84 | 59 | 0.90 | - | 1.00 x 1.10 | 30 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 95 | 75 | 0.90 | - | 1.00 x 1.10 | 50 |

## Frost (the Frost kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.33 | 0.63 | - | - | 0.63 | +0.41 | 1.00 x 1.00 | 10 |
| String's last hit | land three hits first | 1.00 | 0.20 | 0.57 | 0.34 | 66 | 37 | 0.68 | -0.03 | 1.00 x 1.00 | 32 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.11 | 0.42 | 0.34 | 54 | 24 | 0.47 | +0.03 | 1.00 x 1.00 | 35 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.11 | 0.42 | 0.34 | 61 | 31 | 0.58 | +0.03 | 1.00 x 1.00 | 39 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.11 | 0.42 | 0.34 | 71 | 42 | 0.75 | +0.03 | 1.00 x 1.00 | 46 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.13 | 0.44 | 0.29 | 48 | 19 | 0.37 | -0.02 | 1.00 x 1.00 | 20 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.13 | 0.44 | 0.29 | 48 | 19 | 0.37 | -0.02 | 1.00 x 1.00 | 20 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.13 | 0.52 | 0.34 | 59 | 29 | 0.56 | -0.05 | 1.07 x 1.07 | 28 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.13 | 0.52 | 0.34 | 59 | 29 | 0.56 | -0.05 | 1.07 x 1.07 | 28 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.13 | 0.61 | 0.40 | 71 | 42 | 0.75 | -0.07 | 1.30 x 1.15 | 36 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.13 | 0.61 | 0.40 | 71 | 42 | 0.75 | -0.07 | 1.30 x 1.15 | 36 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.46 | 56 | 26 | 0.50 | - | 1.00 x 1.00 | 39 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.46 | 75 | 46 | 0.81 | - | 1.00 x 1.00 | 39 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.46 | 86 | 62 | 0.90 | - | 1.00 x 1.00 | 65 |

## Tempest (the Tempest kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.13 | 0.32 | 0.50 | - | - | 0.50 | +0.31 | 1.10 x 1.00 | 7 |
| String's last hit | land three hits first | 0.96 | 0.14 | 0.45 | 0.27 | 66 | 37 | 0.68 | -0.04 | 1.10 x 1.00 | 21 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.08 | 0.34 | 0.27 | 54 | 24 | 0.47 | +0.01 | 1.10 x 1.00 | 23 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.08 | 0.34 | 0.27 | 61 | 31 | 0.58 | +0.01 | 1.10 x 1.00 | 26 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.08 | 0.34 | 0.27 | 71 | 42 | 0.75 | +0.01 | 1.10 x 1.00 | 30 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.10 | 0.36 | 0.23 | 48 | 19 | 0.37 | -0.04 | 1.10 x 1.00 | 13 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.10 | 0.36 | 0.23 | 48 | 19 | 0.37 | -0.04 | 1.10 x 1.00 | 13 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.10 | 0.42 | 0.27 | 59 | 29 | 0.56 | -0.06 | 1.18 x 1.07 | 18 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.10 | 0.42 | 0.27 | 59 | 29 | 0.56 | -0.06 | 1.18 x 1.07 | 18 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.10 | 0.49 | 0.32 | 71 | 42 | 0.75 | -0.07 | 1.43 x 1.15 | 24 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.10 | 0.49 | 0.32 | 71 | 42 | 0.75 | -0.07 | 1.43 x 1.15 | 24 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.36 | 56 | 26 | 0.50 | - | 1.10 x 1.00 | 26 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.36 | 75 | 46 | 0.81 | - | 1.10 x 1.00 | 26 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.36 | 86 | 62 | 0.90 | - | 1.10 x 1.00 | 42 |

## Trickster (the Trickster kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.09 | 0.27 | 0.55 | - | - | 0.55 | +0.37 | 1.00 x 0.95 | 7 |
| String's last hit | land three hits first | 0.80 | 0.15 | 0.45 | 0.30 | 65 | 35 | 0.65 | +0.00 | 1.00 x 0.95 | 22 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.09 | 0.34 | 0.30 | 53 | 23 | 0.45 | +0.05 | 1.00 x 0.95 | 24 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.09 | 0.34 | 0.30 | 59 | 29 | 0.55 | +0.05 | 1.00 x 0.95 | 27 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.09 | 0.34 | 0.30 | 69 | 40 | 0.72 | +0.05 | 1.00 x 0.95 | 32 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.10 | 0.36 | 0.25 | 47 | 18 | 0.35 | -0.00 | 1.00 x 0.95 | 14 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.10 | 0.36 | 0.25 | 47 | 18 | 0.35 | -0.00 | 1.00 x 0.95 | 14 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.10 | 0.41 | 0.30 | 58 | 28 | 0.53 | -0.01 | 1.07 x 1.02 | 19 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.10 | 0.41 | 0.30 | 58 | 28 | 0.53 | -0.01 | 1.07 x 1.02 | 19 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.10 | 0.47 | 0.35 | 69 | 40 | 0.72 | -0.02 | 1.30 x 1.09 | 25 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.10 | 0.47 | 0.35 | 69 | 40 | 0.72 | -0.02 | 1.30 x 1.09 | 25 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 55 | 25 | 0.48 | - | 1.00 x 0.95 | 27 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 73 | 44 | 0.78 | - | 1.00 x 0.95 | 27 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 84 | 58 | 0.90 | - | 1.00 x 0.95 | 45 |

## Beast (the Beast kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.09 | 0.29 | 0.55 | - | - | 0.55 | +0.35 | 0.90 x 1.30 | 9 |
| String's last hit | land three hits first | 0.86 | 0.16 | 0.49 | 0.30 | 70 | 41 | 0.73 | -0.02 | 0.90 x 1.30 | 28 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.09 | 0.36 | 0.30 | 57 | 27 | 0.52 | +0.03 | 0.90 x 1.30 | 30 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.09 | 0.36 | 0.30 | 64 | 34 | 0.63 | +0.03 | 0.90 x 1.30 | 33 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.09 | 0.36 | 0.30 | 75 | 47 | 0.82 | +0.03 | 0.90 x 1.30 | 38 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.11 | 0.38 | 0.25 | 50 | 21 | 0.41 | -0.02 | 0.90 x 1.30 | 17 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.11 | 0.38 | 0.25 | 50 | 21 | 0.41 | -0.02 | 0.90 x 1.30 | 17 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.11 | 0.45 | 0.30 | 62 | 33 | 0.61 | -0.04 | 0.97 x 1.40 | 24 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.11 | 0.45 | 0.30 | 62 | 33 | 0.61 | -0.04 | 0.97 x 1.40 | 24 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.11 | 0.51 | 0.35 | 75 | 47 | 0.82 | -0.06 | 1.17 x 1.49 | 31 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.11 | 0.51 | 0.35 | 75 | 47 | 0.82 | -0.06 | 1.17 x 1.49 | 31 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 59 | 29 | 0.55 | - | 0.90 x 1.30 | 33 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 78 | 51 | 0.88 | - | 0.90 x 1.30 | 33 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 90 | 68 | 0.90 | - | 0.90 x 1.30 | 55 |

## Dragon (the Dragon kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.34 | 0.55 | - | - | 0.55 | +0.33 | 1.15 x 1.00 | 8 |
| String's last hit | land three hits first | 1.02 | 0.21 | 0.58 | 0.30 | 74 | 45 | 0.79 | -0.08 | 1.15 x 1.00 | 25 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.11 | 0.43 | 0.30 | 60 | 30 | 0.56 | -0.01 | 1.15 x 1.00 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.11 | 0.43 | 0.30 | 67 | 37 | 0.68 | -0.01 | 1.15 x 1.00 | 30 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.11 | 0.43 | 0.30 | 79 | 52 | 0.88 | -0.01 | 1.15 x 1.00 | 35 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.14 | 0.45 | 0.25 | 53 | 23 | 0.45 | -0.06 | 1.15 x 1.00 | 15 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.14 | 0.45 | 0.25 | 53 | 23 | 0.45 | -0.06 | 1.15 x 1.00 | 15 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.14 | 0.53 | 0.30 | 66 | 36 | 0.66 | -0.09 | 1.24 x 1.07 | 22 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.14 | 0.53 | 0.30 | 66 | 36 | 0.66 | -0.09 | 1.24 x 1.07 | 22 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.14 | 0.61 | 0.35 | 79 | 52 | 0.88 | -0.12 | 1.49 x 1.15 | 28 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.14 | 0.61 | 0.35 | 79 | 52 | 0.88 | -0.12 | 1.49 x 1.15 | 28 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 62 | 32 | 0.60 | - | 1.15 x 1.00 | 30 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 82 | 57 | 0.90 | - | 1.15 x 1.00 | 30 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.40 | 95 | 75 | 0.90 | - | 1.15 x 1.00 | 50 |

## Bruiser (the Bruiser kit)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.13 | 0.38 | 0.63 | - | - | 0.63 | +0.39 | 1.00 x 1.20 | 11 |
| String's last hit | land three hits first | 1.12 | 0.23 | 0.65 | 0.34 | 80 | 54 | 0.90 | -0.07 | 1.00 x 1.20 | 34 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.13 | 0.47 | 0.34 | 66 | 36 | 0.66 | +0.01 | 1.00 x 1.20 | 36 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.13 | 0.47 | 0.34 | 73 | 45 | 0.79 | +0.01 | 1.00 x 1.20 | 40 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.13 | 0.47 | 0.34 | 86 | 62 | 0.90 | +0.01 | 1.00 x 1.20 | 47 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.16 | 0.50 | 0.29 | 58 | 28 | 0.53 | -0.05 | 1.00 x 1.20 | 21 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.16 | 0.50 | 0.29 | 58 | 28 | 0.53 | -0.05 | 1.00 x 1.20 | 21 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.16 | 0.59 | 0.34 | 72 | 43 | 0.76 | -0.09 | 1.07 x 1.29 | 29 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.16 | 0.59 | 0.34 | 72 | 43 | 0.76 | -0.09 | 1.07 x 1.29 | 29 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.16 | 0.68 | 0.40 | 86 | 62 | 0.90 | -0.12 | 1.30 x 1.38 | 38 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.16 | 0.68 | 0.40 | 86 | 62 | 0.90 | -0.12 | 1.30 x 1.38 | 38 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.46 | 68 | 38 | 0.70 | - | 1.00 x 1.20 | 40 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.46 | 90 | 68 | 0.90 | - | 1.00 x 1.20 | 40 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.46 | 95 | 75 | 0.90 | - | 1.00 x 1.20 | 68 |

## Sniper (no kit wears this class today)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.33 | 0.50 | - | - | 0.50 | +0.27 | 1.29 x 1.00 | 6 |
| String's last hit | land three hits first | 1.00 | 0.20 | 0.57 | 0.27 | 60 | 30 | 0.56 | -0.11 | 1.29 x 1.00 | 20 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.11 | 0.42 | 0.27 | 48 | 20 | 0.37 | -0.04 | 1.29 x 1.00 | 22 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.11 | 0.42 | 0.27 | 54 | 24 | 0.47 | -0.04 | 1.29 x 1.00 | 24 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.11 | 0.42 | 0.27 | 64 | 34 | 0.63 | -0.04 | 1.29 x 1.00 | 28 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.13 | 0.44 | 0.23 | 43 | 15 | 0.28 | -0.09 | 1.42 x 1.00 | 12 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.13 | 0.44 | 0.23 | 43 | 15 | 0.28 | -0.09 | 1.42 x 1.00 | 12 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.13 | 0.52 | 0.27 | 53 | 24 | 0.45 | -0.12 | 1.53 x 1.07 | 17 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.13 | 0.52 | 0.27 | 53 | 24 | 0.45 | -0.12 | 1.53 x 1.07 | 17 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.13 | 0.61 | 0.32 | 64 | 34 | 0.63 | -0.16 | 1.84 x 1.15 | 22 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.13 | 0.61 | 0.32 | 64 | 34 | 0.63 | -0.16 | 1.84 x 1.15 | 22 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.36 | 50 | 21 | 0.40 | - | 1.29 x 1.00 | 24 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.36 | 67 | 37 | 0.68 | - | 1.29 x 1.00 | 24 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.36 | 77 | 49 | 0.85 | - | 1.29 x 1.00 | 40 |

## Slayer (no kit wears this class today)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.20 | 0.55 | 0.47 | - | - | 0.47 | +0.12 | 1.10 x 1.00 | 5 |
| String's last hit | land three hits first | 1.65 | 0.36 | 0.97 | 0.26 | 61 | 31 | 0.59 | -0.35 | 1.10 x 1.00 | 16 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.20 | 0.69 | 0.26 | 50 | 21 | 0.40 | -0.23 | 1.10 x 1.00 | 18 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.20 | 0.69 | 0.26 | 56 | 26 | 0.50 | -0.23 | 1.10 x 1.00 | 20 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.20 | 0.69 | 0.26 | 66 | 36 | 0.66 | -0.23 | 1.10 x 1.00 | 23 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.08 | 0.32 | 0.21 | 44 | 16 | 0.30 | -0.02 | 1.10 x 1.00 | 10 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.08 | 0.32 | 0.21 | 44 | 16 | 0.30 | -0.02 | 1.10 x 1.00 | 10 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.08 | 0.37 | 0.26 | 55 | 25 | 0.48 | -0.03 | 1.18 x 1.07 | 14 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.08 | 0.37 | 0.26 | 55 | 25 | 0.48 | -0.03 | 1.18 x 1.07 | 14 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.08 | 0.42 | 0.30 | 66 | 36 | 0.66 | -0.04 | 1.43 x 1.15 | 18 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.08 | 0.42 | 0.30 | 66 | 36 | 0.66 | -0.04 | 1.43 x 1.15 | 18 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.34 | 52 | 22 | 0.43 | - | 1.10 x 1.00 | 20 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.34 | 69 | 39 | 0.71 | - | 1.10 x 1.00 | 20 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.34 | 79 | 52 | 0.89 | - | 1.10 x 1.00 | 32 |

## Berserker (no kit wears this class today)

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.15 | 0.42 | 0.69 | - | - | 0.69 | +0.41 | 1.20 x 1.25 | 12 |
| String's last hit | land three hits first | 1.27 | 0.27 | 0.74 | 0.38 | 84 | 59 | 0.90 | -0.09 | 1.20 x 1.25 | 38 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.15 | 0.53 | 0.38 | 68 | 39 | 0.71 | -0.01 | 1.20 x 1.25 | 40 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.15 | 0.53 | 0.38 | 76 | 49 | 0.84 | -0.01 | 1.20 x 1.25 | 45 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.15 | 0.53 | 0.38 | 90 | 68 | 0.90 | -0.01 | 1.20 x 1.25 | 52 |
| Charged 2 %, standing | hold M1 0.47 s | 0.47 | 0.18 | 0.56 | 0.32 | 61 | 31 | 0.58 | -0.06 | 1.20 x 1.25 | 23 |
| Charged 2 % at 100 | hold M1 0.47 s | 2.72 | 0.18 | 0.56 | 0.32 | 61 | 31 | 0.58 | -0.06 | 1.20 x 1.25 | 23 |
| Charged 50 %, standing | hold M1 0.85 s | 0.85 | 0.18 | 0.66 | 0.38 | 75 | 47 | 0.82 | -0.11 | 1.29 x 1.34 | 32 |
| Charged 50 % at 100 | hold M1 0.85 s | 3.10 | 0.18 | 0.66 | 0.38 | 75 | 47 | 0.82 | -0.11 | 1.29 x 1.34 | 32 |
| Charged 100 %, standing | hold M1 1.25 s | 1.25 | 0.18 | 0.77 | 0.44 | 90 | 68 | 0.90 | -0.16 | 1.56 x 1.44 | 42 |
| Charged 100 % at 100 | hold M1 1.25 s | 3.50 | 0.18 | 0.77 | 0.44 | 90 | 68 | 0.90 | -0.16 | 1.56 x 1.44 | 42 |
| Dash punch, slowest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.50 | 71 | 42 | 0.75 | - | 1.20 x 1.25 | 45 |
| Dash punch, fastest dash | hold M1, tap Q (spends the dash) | - | - | - | 0.50 | 94 | 74 | 0.90 | - | 1.20 x 1.25 | 45 |
| Dash punch, fastest dash, full charge | hold M1, tap Q (spends the dash) | - | - | - | 0.50 | 95 | 75 | 0.90 | - | 1.20 x 1.25 | 75 |

## The uppercut (hold M1, press Space, on the floor)

Its cooldown is 2.50 s and it is held to the M1 family's ceiling of 95. A target frozen by the Frost kit takes 1.25 times the launch and the lift of the next hit, the launch never above 110. Stagger multiplies launches by 1.00 at most. A body carries at most 120 of knock, however many hits add to it.

| Class | Tap: launch | Tap: lift | Tap: slides | Full (1.05 s of Space): launch | Full: lift | Full: slides | Full, on a frozen target | Startup s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brawler | 37 | 55 | 11 | 80 | 120 | 54 | 100 | 0.14 |
| Inferno | 40 | 59 | 13 | 86 | 129 | 62 | 108 | 0.14 |
| Frost | 35 | 52 | 10 | 76 | 114 | 49 | 95 | 0.15 |
| Tempest | 35 | 52 | 10 | 76 | 114 | 49 | 95 | 0.11 |
| Trickster | 34 | 51 | 10 | 74 | 111 | 46 | 93 | 0.12 |
| Beast | 37 | 55 | 11 | 80 | 120 | 54 | 100 | 0.13 |
| Dragon | 39 | 58 | 12 | 84 | 126 | 59 | 106 | 0.16 |
| Bruiser | 42 | 63 | 15 | 92 | 138 | 71 | 110 | 0.18 |

## How long a slam locks the slammer

A light or medium slam: 0.40 s. A heavy slam: 0.50 s. (Config/CombatConfig sets them to 0.40 and 0.50.)

## The kits' skills, as set

| Kit | Key | Skill | Its numbers |
| --- | --- | --- | --- |
| Boxer | R | Barrage | BeatSeconds 0.12, Beats 6, Cooldown 6, ExitRecovery 0.20, Gain 2, HalfWidth 2.50, Hitstun 0.18, LastHitstun 0.30, LastLaunch 55, LastStagger 12, Length 12, Recovery 0.22, Stagger 5, Startup 0.20, Tall 6 |
| Boxer | T | GutPunch | Contact 6.50, Cooldown 7, Gain 16, Hitstun 0.35, Launch 95, MaxSeconds 0.50, Recovery 0.26, Speed 75, Stagger 25, Startup 0.15 |
| Tempest | R | Twister | Ahead 4, Cooldown 9, Every 0.15, Gain 2, Hitstun 0.20, LastHitstun 0.30, LastLaunch 80, LastStagger 15, LastUp 55, MaxHits 6, Pull 30, Radius 5, Recovery 0.25, Seconds 1.20, Speed 22, Stagger 4, Startup 0.25, Tall 7 |
| Tempest | T | GaleStep | Cooldown 6, Distance 22, Gain 8, Hitstun 0.25, Pull 50, Radius 9, Recovery 0.18, Seconds 0.08, Stagger 8, Startup 0.10, Tall 6 |
| Bruiser | R | Quake | Centre 4, Cooldown 9, Gain 20, Hitstun 0.35, Launch 70, Radius 16, Recovery 0.40, Spread 0.40, Stagger 28, Startup 0.40, Tall 4, Up 70 |
| Bruiser | T | Tackle | ArmorSeconds 0.75, ArmorShare 0.20, CarryEvery 0.10, Contact 5, Cooldown 8, Gain 16, Hitstun 0.35, Launch 85, Recovery 0.26, Seconds 0.60, Speed 75, Stagger 22, Startup 0.12, Turn 0.35, Up 30 |
| Inferno | R | Fireball | Blast 9, Cooldown 7, Gain 18, Hitstun 0.30, Launch 85, Radius 3, Range 40, Recovery 0.28, Speed 85, Stagger 22, Startup 0.22, Tall 6, Up 35 |
| Inferno | T | Combust | Cooldown 7, Gain 14, Hitstun 0.30, Launch 80, Lift 45, Radius 9, Recovery 0.20, Speed 50, Stagger 18, Startup 0.12, Tall 6, Up 78 |
| Frost | R | IceWall | BurstFrom 4, BurstHalfWidth 7, BurstTo 12, Cooldown 8, Gain 16, HalfWidth 2.50, Hitstun 0.40, Launch 25, Range 26, Recovery 0.35, Speed 70, SpikeSeconds 1.50, Stagger 25, Startup 0.30, Tall 6, Up 110 |
| Frost | T | FrostDash | Cooldown 8, FreezeSeconds 1, Gain 8, Radius 6, Recovery 0.12, Seconds 0.36, ShatterBonus 1.25, Speed 110, Startup 0.06, Tall 6, Turn 0.15 |
| Trickster | R | Feint | Behind 3, Cooldown 8, Gain 20, Hitstun 0.35, Launch 75, Punish 0.08, Recovery 0.35, Stagger 25, Startup 0.05, Up 20, Window 0.70 |
| Trickster | T | FlipTrap | Cooldown 6, Fuse 0.45, Gain 3, Hitstun 0.15, LastHitstun 0.30, LastLaunch 55, LastStagger 12, LastUp 25, PopSeconds 0.08, Pops 3, Radius 8, Range 40, Recovery 0.15, Speed 58, Stagger 5, Startup 0.05, Tall 5, Up 56 |
| Beast | R | Maul | Behind 3.50, Cooldown 7, Degrees 75, DragLift 8, DragPush 52, Gain 4, Hitstun 0.20, LastHitstun 0.35, LastLaunch 105, LastReach 11, LastStagger 22, LastUp 40, LungeSeconds 0.55, LungeSpeed 60, RakeSeconds 0.13, Rakes 4, Range 8, Recovery 0.30, Stagger 6, Startup 0.12, Tall 6 |
| Beast | T | BeastLeap | Cooldown 7, Gain 18, Hang 1.60, Hitstun 0.45, Launch 45, Lift 50, MaxSpeed 120, Radius 8, Range 50, Recovery 0.20, Speed 62, Stagger 30, Startup 0.10, Tall 6, Up 46, WatchSeconds 1.60 |
| Dragon | R | DragonBreath | Cooldown 9, EndWidth 9, Every 0.10, Gain 2, Hitstun 0.12, Length 24, MaxTicks 8, MouthWidth 2, Push 30, Recovery 0.30, Seconds 0.80, Stagger 3, Startup 0.35, Tall 6 |
| Dragon | T | Wingbeat | Cooldown 8, Depth 30, Down 60, Drift 20, Gain 10, Hitstun 0.35, Radius 11, Recovery 0.20, Stagger 15, Startup 0.10, Up 92 |

Set but worn by no kit today: AirShot, ArrowRain, BlinkCut, Chop, PowerArrow, Slash, Spin.

