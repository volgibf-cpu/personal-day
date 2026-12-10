from datetime import date
SIGNS = [(1,20,"Козерог"),(2,19,"Водолей"),(3,21,"Рыбы"),(4,20,"Овен"),(5,21,"Телец"),(6,21,"Близнецы"),
 (7,23,"Рак"),(8,23,"Лев"),(9,23,"Дева"),(10,23,"Весы"),(11,22,"Скорпион"),(12,22,"Стрелец"),(12,32,"Козерог")]

def zodiac(d: date) -> str:
    for m, day, name in SIGNS:
        if (d.month, d.day) < (m, day):
            return name
    return "Козерог"

def age(d: date, today: date | None = None) -> int:
    t = today or date.today()
    return t.year - d.year - ((t.month, t.day) < (d.month, d.day))
