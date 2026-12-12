# The balance sheet

Made by `lune run balance_sheet` from the game's own rules and numbers. Do not edit: run it again.

How to read it. **Set-up** is what you must do before the punch is thrown (hold the button, build speed, or land
the hits before it). **Startup** is from the throw to when it can hit. **Whole swing** is how long the throw
commits you if it hits. **Slides** is how far the launch carries someone along the floor if they do nothing.
**Attacker acts first by** is counted from the hit: positive means whoever landed it moves first.

A string hit can follow the one before after 0.31 s. Knocks fade by 60 studs/s every second.
The arena starts 97 studs in radius and shrinks to 18; a fighter is out 60 studs past its edge or on falling off it.

## Brawler

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.10 | 0.31 | 0.55 | - | - | 0.55 | +0.34 | 1.00 x 1.00 | 8 |
| String's last hit | land three hits first | 0.93 | 0.18 | 0.53 | 0.30 | 70 | 41 | 0.73 | -0.05 | 1.00 x 1.00 | 25 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.10 | 0.39 | 0.30 | 69 | 39 | 0.71 | +0.01 | 1.00 x 1.00 | 24 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.10 | 0.39 | 0.30 | 80 | 53 | 0.90 | +0.01 | 1.00 x 1.00 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.10 | 0.39 | 0.30 | 91 | 69 | 1.09 | +0.01 | 1.00 x 1.00 | 30 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.10 | 0.39 | 0.30 | 110 | 101 | 1.40 | +0.01 | 1.00 x 1.00 | 35 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.12 | 0.41 | 0.25 | 46 | 17 | 0.33 | -0.04 | 1.00 x 1.00 | 15 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.12 | 0.41 | 0.25 | 66 | 36 | 0.66 | -0.04 | 1.00 x 1.00 | 15 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.12 | 0.48 | 0.30 | 62 | 33 | 0.61 | -0.07 | 1.07 x 1.07 | 22 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.12 | 0.48 | 0.30 | 82 | 57 | 0.94 | -0.07 | 1.07 x 1.07 | 22 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.12 | 0.56 | 0.35 | 80 | 53 | 0.90 | -0.09 | 1.30 x 1.15 | 28 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.12 | 0.56 | 0.35 | 100 | 83 | 1.23 | -0.09 | 1.30 x 1.15 | 28 |

## Inferno

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.10 | 0.31 | 0.55 | - | - | 0.55 | +0.34 | 1.00 x 1.10 | 8 |
| String's last hit | land three hits first | 0.93 | 0.23 | 0.58 | 0.30 | 80 | 54 | 0.91 | -0.05 | 1.00 x 1.10 | 25 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.10 | 0.39 | 0.30 | 79 | 52 | 0.88 | +0.01 | 1.00 x 1.10 | 24 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.10 | 0.39 | 0.30 | 92 | 71 | 1.10 | +0.01 | 1.00 x 1.10 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.10 | 0.39 | 0.30 | 105 | 92 | 1.32 | +0.01 | 1.00 x 1.10 | 30 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.10 | 0.39 | 0.30 | 126 | 133 | 1.67 | +0.01 | 1.00 x 1.10 | 35 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.12 | 0.41 | 0.25 | 53 | 23 | 0.44 | -0.04 | 1.00 x 1.10 | 15 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.12 | 0.41 | 0.25 | 76 | 48 | 0.83 | -0.04 | 1.00 x 1.10 | 15 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.12 | 0.48 | 0.30 | 72 | 43 | 0.76 | -0.07 | 1.07 x 1.18 | 22 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.12 | 0.48 | 0.30 | 95 | 75 | 1.15 | -0.07 | 1.07 x 1.18 | 22 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.12 | 0.56 | 0.35 | 92 | 71 | 1.10 | -0.09 | 1.30 x 1.26 | 28 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.12 | 0.56 | 0.35 | 115 | 110 | 1.48 | -0.09 | 1.30 x 1.26 | 28 |

## Frost

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.33 | 0.63 | - | - | 0.63 | +0.41 | 1.00 x 1.00 | 10 |
| String's last hit | land three hits first | 1.00 | 0.20 | 0.57 | 0.34 | 63 | 33 | 0.62 | -0.03 | 1.00 x 1.00 | 32 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.11 | 0.42 | 0.34 | 62 | 32 | 0.60 | +0.03 | 1.00 x 1.00 | 31 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.11 | 0.42 | 0.34 | 72 | 43 | 0.77 | +0.03 | 1.00 x 1.00 | 35 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.11 | 0.42 | 0.34 | 82 | 56 | 0.94 | +0.03 | 1.00 x 1.00 | 39 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.11 | 0.42 | 0.34 | 99 | 82 | 1.22 | +0.03 | 1.00 x 1.00 | 46 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.13 | 0.44 | 0.29 | 41 | 14 | 0.29 | -0.02 | 1.00 x 1.00 | 20 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.13 | 0.44 | 0.29 | 59 | 29 | 0.55 | -0.02 | 1.00 x 1.00 | 20 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.13 | 0.52 | 0.34 | 56 | 26 | 0.50 | -0.05 | 1.07 x 1.07 | 28 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.13 | 0.52 | 0.34 | 74 | 46 | 0.80 | -0.05 | 1.07 x 1.07 | 28 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.13 | 0.61 | 0.40 | 72 | 43 | 0.77 | -0.07 | 1.30 x 1.15 | 36 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.13 | 0.61 | 0.40 | 90 | 68 | 1.07 | -0.07 | 1.30 x 1.15 | 36 |

## Tempest

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.13 | 0.32 | 0.50 | - | - | 0.50 | +0.31 | 1.10 x 1.00 | 7 |
| String's last hit | land three hits first | 0.96 | 0.14 | 0.45 | 0.27 | 63 | 33 | 0.62 | -0.04 | 1.10 x 1.00 | 21 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.08 | 0.34 | 0.27 | 62 | 32 | 0.60 | +0.01 | 1.10 x 1.00 | 20 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.08 | 0.34 | 0.27 | 72 | 43 | 0.77 | +0.01 | 1.10 x 1.00 | 23 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.08 | 0.34 | 0.27 | 82 | 56 | 0.94 | +0.01 | 1.10 x 1.00 | 26 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.08 | 0.34 | 0.27 | 99 | 82 | 1.22 | +0.01 | 1.10 x 1.00 | 30 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.10 | 0.36 | 0.23 | 41 | 14 | 0.25 | -0.04 | 1.10 x 1.00 | 13 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.10 | 0.36 | 0.23 | 59 | 29 | 0.55 | -0.04 | 1.10 x 1.00 | 13 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.10 | 0.42 | 0.27 | 56 | 26 | 0.50 | -0.06 | 1.18 x 1.07 | 18 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.10 | 0.42 | 0.27 | 74 | 46 | 0.80 | -0.06 | 1.18 x 1.07 | 18 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.10 | 0.49 | 0.32 | 72 | 43 | 0.77 | -0.07 | 1.43 x 1.15 | 24 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.10 | 0.49 | 0.32 | 90 | 68 | 1.07 | -0.07 | 1.43 x 1.15 | 24 |

## Trickster

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.09 | 0.27 | 0.55 | - | - | 0.55 | +0.37 | 1.00 x 0.95 | 7 |
| String's last hit | land three hits first | 0.80 | 0.15 | 0.45 | 0.30 | 60 | 30 | 0.56 | +0.00 | 1.00 x 0.95 | 22 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.09 | 0.34 | 0.30 | 58 | 28 | 0.54 | +0.05 | 1.00 x 0.95 | 22 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.09 | 0.34 | 0.30 | 68 | 39 | 0.70 | +0.05 | 1.00 x 0.95 | 24 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.09 | 0.34 | 0.30 | 78 | 50 | 0.86 | +0.05 | 1.00 x 0.95 | 27 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.09 | 0.34 | 0.30 | 94 | 73 | 1.12 | +0.05 | 1.00 x 0.95 | 32 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.10 | 0.36 | 0.25 | 39 | 13 | 0.25 | -0.00 | 1.00 x 0.95 | 14 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.10 | 0.36 | 0.25 | 56 | 26 | 0.50 | -0.00 | 1.00 x 0.95 | 14 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.10 | 0.41 | 0.30 | 53 | 24 | 0.45 | -0.01 | 1.07 x 1.02 | 19 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.10 | 0.41 | 0.30 | 70 | 41 | 0.74 | -0.01 | 1.07 x 1.02 | 19 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.10 | 0.47 | 0.35 | 68 | 39 | 0.70 | -0.02 | 1.30 x 1.09 | 25 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.10 | 0.47 | 0.35 | 85 | 60 | 0.98 | -0.02 | 1.30 x 1.09 | 25 |

## Beast

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.09 | 0.29 | 0.55 | - | - | 0.55 | +0.35 | 0.90 x 1.30 | 9 |
| String's last hit | land three hits first | 0.86 | 0.16 | 0.49 | 0.30 | 70 | 41 | 0.73 | -0.02 | 0.90 x 1.30 | 28 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.09 | 0.36 | 0.30 | 69 | 39 | 0.71 | +0.03 | 0.90 x 1.30 | 26 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.09 | 0.36 | 0.30 | 80 | 53 | 0.90 | +0.03 | 0.90 x 1.30 | 30 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.09 | 0.36 | 0.30 | 91 | 69 | 1.09 | +0.03 | 0.90 x 1.30 | 33 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.09 | 0.36 | 0.30 | 110 | 101 | 1.40 | +0.03 | 0.90 x 1.30 | 38 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.11 | 0.38 | 0.25 | 46 | 17 | 0.33 | -0.02 | 0.90 x 1.30 | 17 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.11 | 0.38 | 0.25 | 66 | 36 | 0.66 | -0.02 | 0.90 x 1.30 | 17 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.11 | 0.45 | 0.30 | 62 | 33 | 0.61 | -0.04 | 0.97 x 1.40 | 24 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.11 | 0.45 | 0.30 | 82 | 57 | 0.94 | -0.04 | 0.97 x 1.40 | 24 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.11 | 0.51 | 0.35 | 80 | 53 | 0.90 | -0.06 | 1.17 x 1.49 | 31 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.11 | 0.51 | 0.35 | 100 | 83 | 1.23 | -0.06 | 1.17 x 1.49 | 31 |

## Dragon

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.34 | 0.55 | - | - | 0.55 | +0.33 | 1.15 x 1.00 | 8 |
| String's last hit | land three hits first | 1.02 | 0.21 | 0.58 | 0.30 | 77 | 49 | 0.85 | -0.08 | 1.15 x 1.00 | 25 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.11 | 0.43 | 0.30 | 76 | 48 | 0.83 | -0.01 | 1.15 x 1.00 | 24 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.11 | 0.43 | 0.30 | 88 | 65 | 1.03 | -0.01 | 1.15 x 1.00 | 27 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.11 | 0.43 | 0.30 | 100 | 84 | 1.24 | -0.01 | 1.15 x 1.00 | 30 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.11 | 0.43 | 0.30 | 121 | 122 | 1.58 | -0.01 | 1.15 x 1.00 | 35 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.14 | 0.45 | 0.25 | 50 | 21 | 0.40 | -0.06 | 1.15 x 1.00 | 15 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.14 | 0.45 | 0.25 | 72 | 44 | 0.77 | -0.06 | 1.15 x 1.00 | 15 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.14 | 0.53 | 0.30 | 69 | 39 | 0.71 | -0.09 | 1.24 x 1.07 | 22 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.14 | 0.53 | 0.30 | 91 | 69 | 1.08 | -0.09 | 1.24 x 1.07 | 22 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.14 | 0.61 | 0.35 | 88 | 65 | 1.03 | -0.12 | 1.49 x 1.15 | 28 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.14 | 0.61 | 0.35 | 110 | 101 | 1.40 | -0.12 | 1.49 x 1.15 | 28 |

## Bruiser

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.13 | 0.38 | 0.63 | - | - | 0.63 | +0.39 | 1.00 x 1.20 | 11 |
| String's last hit | land three hits first | 1.12 | 0.23 | 0.65 | 0.34 | 91 | 69 | 1.08 | -0.07 | 1.00 x 1.20 | 34 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.13 | 0.47 | 0.34 | 89 | 67 | 1.06 | +0.01 | 1.00 x 1.20 | 32 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.13 | 0.47 | 0.34 | 104 | 90 | 1.30 | +0.01 | 1.00 x 1.20 | 36 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.13 | 0.47 | 0.34 | 119 | 117 | 1.54 | +0.01 | 1.00 x 1.20 | 40 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.13 | 0.47 | 0.34 | 143 | 170 | 1.95 | +0.01 | 1.00 x 1.20 | 47 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.16 | 0.50 | 0.29 | 59 | 29 | 0.56 | -0.05 | 1.00 x 1.20 | 21 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.16 | 0.50 | 0.29 | 85 | 61 | 0.99 | -0.05 | 1.00 x 1.20 | 21 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.16 | 0.59 | 0.34 | 81 | 55 | 0.92 | -0.09 | 1.07 x 1.29 | 29 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.16 | 0.59 | 0.34 | 107 | 96 | 1.35 | -0.09 | 1.07 x 1.29 | 29 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.16 | 0.68 | 0.40 | 104 | 90 | 1.30 | -0.12 | 1.30 x 1.38 | 38 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.16 | 0.68 | 0.40 | 130 | 141 | 1.73 | -0.12 | 1.30 x 1.38 | 38 |

## Sniper

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.11 | 0.33 | 0.50 | - | - | 0.50 | +0.27 | 1.29 x 1.00 | 6 |
| String's last hit | land three hits first | 1.00 | 0.20 | 0.57 | 0.27 | 49 | 20 | 0.38 | -0.11 | 1.29 x 1.00 | 20 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.11 | 0.42 | 0.27 | 48 | 19 | 0.37 | -0.04 | 1.29 x 1.00 | 19 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.11 | 0.42 | 0.27 | 56 | 26 | 0.50 | -0.04 | 1.29 x 1.00 | 22 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.11 | 0.42 | 0.27 | 64 | 34 | 0.63 | -0.04 | 1.29 x 1.00 | 24 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.11 | 0.42 | 0.27 | 77 | 49 | 0.85 | -0.04 | 1.29 x 1.00 | 28 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.13 | 0.44 | 0.23 | 32 | 9 | 0.23 | -0.09 | 1.42 x 1.00 | 12 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.13 | 0.44 | 0.23 | 46 | 18 | 0.33 | -0.09 | 1.42 x 1.00 | 12 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.13 | 0.52 | 0.27 | 44 | 16 | 0.30 | -0.12 | 1.53 x 1.07 | 17 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.13 | 0.52 | 0.27 | 58 | 28 | 0.53 | -0.12 | 1.53 x 1.07 | 17 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.13 | 0.61 | 0.32 | 56 | 26 | 0.50 | -0.16 | 1.84 x 1.15 | 22 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.13 | 0.61 | 0.32 | 70 | 41 | 0.73 | -0.16 | 1.84 x 1.15 | 22 |

## Slayer

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.20 | 0.55 | 0.47 | - | - | 0.47 | +0.12 | 1.10 x 1.00 | 5 |
| String's last hit | land three hits first | 1.65 | 0.36 | 0.97 | 0.26 | 52 | 23 | 0.44 | -0.35 | 1.10 x 1.00 | 16 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.07 | 0.30 | 0.26 | 52 | 22 | 0.43 | +0.03 | 1.10 x 1.00 | 16 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.07 | 0.30 | 0.26 | 60 | 30 | 0.57 | +0.03 | 1.10 x 1.00 | 18 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.07 | 0.30 | 0.26 | 68 | 39 | 0.71 | +0.03 | 1.10 x 1.00 | 20 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.07 | 0.30 | 0.26 | 82 | 57 | 0.94 | +0.03 | 1.10 x 1.00 | 23 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.08 | 0.32 | 0.21 | 34 | 10 | 0.21 | -0.02 | 1.10 x 1.00 | 10 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.08 | 0.32 | 0.21 | 49 | 20 | 0.39 | -0.02 | 1.10 x 1.00 | 10 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.08 | 0.37 | 0.26 | 47 | 18 | 0.35 | -0.03 | 1.18 x 1.07 | 14 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.08 | 0.37 | 0.26 | 62 | 32 | 0.60 | -0.03 | 1.18 x 1.07 | 14 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.08 | 0.42 | 0.30 | 60 | 30 | 0.57 | -0.04 | 1.43 x 1.15 | 18 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.08 | 0.42 | 0.30 | 75 | 47 | 0.82 | -0.04 | 1.43 x 1.15 | 18 |

## Berserker

| Punch | What it takes | Set-up s | Startup s | Whole swing s | Victim stunned s | Launch studs/s | Slides studs | Victim can't dash or jump s | Attacker acts first by s | Hit area (reach x width) | Stagger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| String hit 1 to 3 | tap M1 | 0.00 | 0.15 | 0.42 | 0.69 | - | - | 0.69 | +0.41 | 1.20 x 1.25 | 12 |
| String's last hit | land three hits first | 1.27 | 0.27 | 0.74 | 0.38 | 98 | 80 | 1.20 | -0.09 | 1.20 x 1.25 | 38 |
| Running punch at 45 | tap M1 while that fast | 1.00 | 0.15 | 0.53 | 0.38 | 96 | 77 | 1.17 | -0.01 | 1.20 x 1.25 | 36 |
| Running punch at 60 | tap M1 while that fast | 1.35 | 0.15 | 0.53 | 0.38 | 112 | 105 | 1.43 | -0.01 | 1.20 x 1.25 | 40 |
| Running punch at 75 | tap M1 while that fast | 1.69 | 0.15 | 0.53 | 0.38 | 128 | 136 | 1.70 | -0.01 | 1.20 x 1.25 | 45 |
| Running punch at 100 | tap M1 while that fast | 2.25 | 0.15 | 0.53 | 0.38 | 154 | 198 | 2.13 | -0.01 | 1.20 x 1.25 | 52 |
| Charged 2 %, standing | hold M1 0.20 s | 0.20 | 0.18 | 0.56 | 0.32 | 64 | 34 | 0.63 | -0.06 | 1.20 x 1.25 | 23 |
| Charged 2 % at 100 | hold M1 0.20 s | 2.45 | 0.18 | 0.56 | 0.32 | 92 | 71 | 1.10 | -0.06 | 1.20 x 1.25 | 23 |
| Charged 50 %, standing | hold M1 0.68 s | 0.68 | 0.18 | 0.66 | 0.38 | 88 | 64 | 1.02 | -0.11 | 1.29 x 1.34 | 32 |
| Charged 50 % at 100 | hold M1 0.68 s | 2.93 | 0.18 | 0.66 | 0.38 | 115 | 111 | 1.49 | -0.11 | 1.29 x 1.34 | 32 |
| Charged 100 %, standing | hold M1 1.18 s | 1.18 | 0.18 | 0.77 | 0.44 | 112 | 105 | 1.43 | -0.16 | 1.56 x 1.44 | 42 |
| Charged 100 % at 100 | hold M1 1.18 s | 3.43 | 0.18 | 0.77 | 0.44 | 140 | 163 | 1.90 | -0.16 | 1.56 x 1.44 | 42 |

## The kits' skills (Config/CombatConfig.Specials), as set

| Name | Cooldown | Startup | Recovery | Launch | Hitstun | Stagger | Radius | Range | Speed | Seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AirShot | 0.80 | 0.05 | 0.20 | 55 | 0.30 | 18 | 3.20 | 25 | 260 | - |
| ArrowRain | 9 | 0.16 | 0.20 | - | 0.20 | 9 | 5 | - | - | - |
| Barrage | 6 | 0.20 | 0.22 | - | 0.18 | 5 | - | - | - | - |
| BeastLeap | 7 | 0.10 | 0.20 | 45 | 0.45 | 30 | 8 | 50 | 62 | - |
| BlinkCut | 7 | 0.18 | 0.27 | 50 | 0.35 | 20 | - | 8 | - | 0.08 |
| Chop | 8 | 0.43 | 0.40 | 30 | 0.60 | 55 | - | 9.50 | - | - |
| Combust | 7 | 0.12 | 0.20 | 80 | 0.30 | 18 | 9 | - | 50 | - |
| DragonBreath | 9 | 0.35 | 0.30 | - | 0.12 | 3 | - | - | - | 0.80 |
| Feint | 8 | 0.05 | 0.35 | 75 | 0.35 | 25 | - | - | - | - |
| Fireball | 7 | 0.22 | 0.28 | 85 | 0.30 | 22 | 3 | 40 | 85 | - |
| FlipTrap | 6 | 0.05 | 0.15 | - | 0.15 | 5 | 8 | 40 | 58 | - |
| FrostDash | 8 | 0.06 | 0.12 | - | - | - | 6 | - | 110 | 0.36 |
| GaleStep | 6 | 0.10 | 0.18 | - | 0.25 | 8 | 9 | - | - | 0.08 |
| GutPunch | 7 | 0.15 | 0.26 | 95 | 0.35 | 25 | - | - | 75 | - |
| IceWall | 8 | 0.30 | 0.35 | 25 | 0.40 | 25 | - | 26 | 70 | - |
| Maul | 7 | 0.12 | 0.30 | - | 0.20 | 6 | - | 8 | - | - |
| PowerArrow | 8 | 0.33 | 0.30 | 115 | 0.35 | 25 | 3.20 | 25 | 260 | - |
| Quake | 9 | 0.40 | 0.40 | 70 | 0.35 | 28 | 16 | - | - | - |
| Slash | 7 | 0.24 | 0.27 | 70 | 0.30 | 20 | - | 30 | 110 | - |
| Spin | 9 | 0.28 | 0.35 | 80 | 0.30 | 22 | 6.50 | - | 45 | 0.60 |
| Tackle | 8 | 0.12 | 0.26 | 85 | 0.35 | 22 | - | - | 75 | 0.60 |
| Twister | 9 | 0.25 | 0.25 | - | 0.20 | 4 | 5 | - | 22 | 1.20 |
| Wingbeat | 8 | 0.10 | 0.20 | - | 0.35 | 15 | 11 | - | - | - |

## Other moves (top-level settings with a launch or a hitstun)

| Name | Cooldown | Startup | Recovery | Launch | LaunchMin | LaunchMax | Hitstun | Stagger | Lift |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DashPunch | - | - | - | - | - | - | 0.40 | 30 | - |

