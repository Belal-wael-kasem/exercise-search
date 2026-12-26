"""Writes 20 hand-made exercises so the team can work before the crawler is ready."""
import json

# title | instructions | primary muscles | secondary muscles | equipment
ROWS = """Dumbbell Floor Press|Lie on the floor and press two dumbbells up over your chest.|chest|triceps,shoulders|dumbbell
Dumbbell Bench Press|Lie on a flat bench and press two dumbbells up from your chest.|chest|triceps,shoulders|dumbbell,bench
Dumbbell Fly|Lie on a bench and open your arms wide holding dumbbells.|chest|shoulders|dumbbell,bench
Push-Up|Keep your body straight and lower your chest to the floor, then push up.|chest|triceps,shoulders|bodyweight
Barbell Bench Press|Lie on a bench and press the barbell up from your chest.|chest|triceps,shoulders|barbell,bench
Cable Crossover|Stand between cables and bring the handles together in front of your chest.|chest|shoulders|cable
Dumbbell Row|Bend forward and pull the dumbbell toward your hip.|back|biceps|dumbbell
Pull-Up|Hang from the bar and pull until your chin passes it.|back|biceps|pull-up bar
Lat Pulldown|Sit at the machine and pull the bar down to your upper chest.|back|biceps|cable
Dumbbell Shoulder Press|Stand and press the dumbbells overhead.|shoulders|triceps|dumbbell
Lateral Raise|Raise the dumbbells out to your sides until shoulder height.|shoulders||dumbbell
Dumbbell Curl|Curl the dumbbells up while keeping your elbows still.|biceps|forearms|dumbbell
Triceps Dip|Lower your body between parallel bars and press back up.|triceps|chest,shoulders|dip bars
Bodyweight Squat|Bend your knees and hips to lower down, then stand up.|quadriceps|glutes|bodyweight
Jump Squat|Squat down and jump up explosively.|quadriceps|glutes,calves|bodyweight
Goblet Squat|Hold one dumbbell at your chest and squat.|quadriceps|glutes|dumbbell
Romanian Deadlift|Push your hips back and lower the barbell along your legs.|hamstrings|glutes,back|barbell
Walking Lunge|Step forward into a lunge and alternate legs.|quadriceps|glutes|bodyweight
Plank|Hold a straight body position on your forearms.|abdominals|shoulders|bodyweight
Crunch|Lie on your back and curl your shoulders toward your hips.|abdominals||bodyweight"""


def split(text):
    return text.split(",") if text else []


with open("data/exercises.jsonl", "w", encoding="utf-8") as f:
    for i, line in enumerate(ROWS.splitlines(), 1):
        title, instructions, primary, secondary, equipment = line.split("|")
        f.write(json.dumps({
            "id": i, "url": f"sample://{i}", "title": title,
            "instructions": instructions,
            "primary_muscles": split(primary),
            "secondary_muscles": split(secondary),
            "equipment": split(equipment),
        }) + "\n")
print("saved data/exercises.jsonl")
