# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 20:20:05 2026

@author: moizm
"""

import datetime
import json
import os

FOODFILE = "foods.json"
LOGFILE = "logs.json"
GOALFILE = "goals.json"

def save_foods(foods): #function for saving new foods
    with open(FOODFILE, "w") as f: #opens the file for writing and nicknames it f for convenience while open, closes automatically (indentation)
        json.dump([vars(food) for food in foods], f) #convert each food into a dictionary with its attributes, put those in a list and dump the list into the open file as something JSON compatible

def load_foods(): # 
    if not os.path.exists(FOODFILE):   #if the file doesnt already exist it creates an empty list
        return []
    with open(FOODFILE) as f: #opens the file for reading
        data = json.load(f) #converts the list in the JSON file back into python dict
    return [Food(**item) for item in data]

def save_log(log):
    with open(LOGFILE, "w") as f:
        json.dump(log, f)

def load_log():
    if not os.path.exists(LOGFILE):
        return {}
    with open(LOGFILE) as f:
        return json.load(f)
    
def save_goals(goals):
    with open(GOALFILE, "w") as f:
        json.dump(goals, f)

def load_goals():
    if not os.path.exists(GOALFILE):
        return None
    with open(GOALFILE) as f:
        return json.load(f)



class Food: #create a Food clas
    def __init__(self, name, container_price, container_amount,
                 label_serving, calories, protein, carbs, fats):
        self.name = name
        self.container_price = container_price
        self.container_amount = container_amount
        self.label_serving = label_serving
        self.calories = calories
        self.protein = protein
        self.carbs = carbs
        self.fats = fats

    def portion_values(self, amount):
        factor = amount / self.label_serving
        return {
            "calories": self.calories * factor,
            "protein": self.protein * factor,
            "carbs": self.carbs * factor,
            "fats": self.fats * factor,
            "cost": self.container_price / self.container_amount * amount,
        }


def update_element(name, category, new_value):
    foods = load_foods()
    found = False
    for food in foods:
        if food.name == name:
            found = True
            if category == "name":
                food.name = new_value
            elif category == "container_price":
                food.container_price = new_value
            elif category == "container_amount":
                food.container_amount = new_value
            elif category == "label_serving":
                food.label_serving = new_value
            elif category == "calories":
                food.calories = new_value
            elif category == "protein":
                food.protein = new_value
            elif category == "carbs":
                food.carbs = new_value
            elif category == "fats":
                food.fats = new_value
            else:
                print("Invalid category choosen!")
                return
    if not found:
        print("Food not found")
        return
    save_foods(foods)

def new_food_prompt():
    name = input("Name: ")
    container_price = float(input("Container Price: "))
    container_amount = float(input("Container Amount: "))
    label_serving = float(input("Label Serving: "))
    calories = float(input("Calories: "))
    protein = float(input("Protein: "))
    carbs = float(input("Carbs: "))
    fats = float(input("Fats: "))
    return Food(name, container_price, container_amount, label_serving, calories, protein, carbs, fats)
    
def add_food(new_food):
    foods = load_foods()
    for food in foods:
        if food.name == new_food.name:
            print("Food already exists!")
            return
    foods.append(new_food)
    save_foods(foods)

def delete_food(name):
    foods = load_foods()
    found = False
    for food in foods:
        if food.name == name:
            foods.remove(food)
            found = True
            break
    if not found:
        print("Food not found")
        return
    save_foods(foods)
    
def list_foods():
    foods = load_foods()
    if foods == []:
        print("No foods saved yet!")
        return
    counter = 0
    for food in foods:
        print(f"{counter}. {food.name} | {food.calories} cal | {food.protein}g protein | ${food.container_price}")
        counter += 1
    return

def get_food(name):
    foods = load_foods()
    for food in foods:
        if food.name == name:
            return food
    print("Food not found!")
    return

def log_food(name, amount, day=None):
    if day is None:
        day = str(datetime.date.today())
    food = get_food(name)
    if food is None:
        return None
    new_entry = food.portion_values(amount)
    add = {"name": name, "amount": amount}
    new_entry.update(add)
    log = load_log()
    log.setdefault(day, [])
    log[day].append(new_entry)
    save_log(log)
    print(f"Logged {amount} of {name} on {day}")

def daily_totals(day = None):
    if day == None:
        day = str(datetime.date.today())
    log = load_log()
    calories = 0
    protein = 0
    carbs = 0
    fats = 0
    cost = 0
    for entry in log.get(day, []):
        calories += entry["calories"]
        protein += entry["protein"]
        carbs += entry["carbs"]
        fats += entry["fats"]
        cost += entry["cost"]
    
    return {"date" : day, "calories" : calories, "protein" : protein, "carbs" : carbs, "fats" : fats, "cost" : cost}

def set_goals_prompt():
    calories = float(input("Please enter daily calorie goal: "))
    protein = float(input("Please enter daily protein goal: "))
    cost = float(input("Please enter daily cost goal: "))
    
    return {"calories" : calories, "protein" : protein, "cost" : cost}

def show_log(day=None):
    if day is None:
        day = str(datetime.date.today())
    entries = load_log().get(day, [])
    if not entries:
        print("Nothing logged that day.")
        return
    for i, entry in enumerate(entries):
        print(f"{i}. {entry['name']} | {entry['amount']} | {entry['calories']:.0f} cal | {entry['protein']:.1f}g protein | ${entry['cost']:.2f}")

def remove_entry(index, day=None):
    if day is None:
        day = str(datetime.date.today())
    log = load_log()
    entries = log.get(day, [])
    if index < 0 or index >= len(entries):
        print("No entry with that number.")
        return
    removed = entries.pop(index)
    save_log(log)
    print(f"Removed {removed['name']}")
    
def show_progress(day = None):
    if day is None:
        day = str(datetime.date.today())
    goals = load_goals()
    if goals is None:
        print("No goals set yet. Run goals = set_goals_prompt() then save_goals(goals).")
        return
    totals = daily_totals(day)
    
    print(f"Progress for {day}")
    for key in goals:
        total = totals[key]
        goal = goals[key]
        left = goal - total
        if key == "protein":
            status = "to go" if left > 0 else "met goal"
        else:
            status = "left" if left >= 0 else "met"
        if key == "cost":
            print(f"{key}: ${total:.2f} / ${goal:.2f} ({abs(left):.2f} {status})")
        else:
            print(f"{key}: {total:.0f} / {goal:.0f} ({abs(left):.0f} {status})")
def ask_day():
    day = input("Date (YYYY-MM-DD), or press Enter for today: ").strip()
    if day == "":
        return None
    return day

def menu():
    while True:
        print("\n--- Food Budget ---")
        print("1. Log a food")
        print("2. Show progress")
        print("3. Show log")
        print("4. Remove a log entry")
        print("5. List foods")
        print("6. Add a food")
        print("7. Update a food")
        print("8. Delete a food")
        print("9. Set goals")
        print("0. Quit")
        choice = input("Choose: ").strip()

        try:
            if choice == "1":
                name = input("Food name: ")
                amount = float(input("Amount: "))
                log_food(name, amount, ask_day())
            elif choice == "2":
                show_progress(ask_day())
            elif choice == "3":
                show_log(ask_day())
            elif choice == "4":
                day = ask_day()
                show_log(day)
                index = int(input("Entry number to remove: "))
                remove_entry(index, day)
            elif choice == "5":
                list_foods()
            elif choice == "6":
                add_food(new_food_prompt())
            elif choice == "7":
                name = input("Food name: ")
                category = input("Field (name, container_price, container_amount, label_serving, calories, protein, carbs, fats): ")
                if category == "name":
                    new_value = input("New name: ")
                else:
                    new_value = float(input("New value: "))
                update_element(name, category, new_value)
            elif choice == "8":
                delete_food(input("Food name: "))
            elif choice == "9":
                save_goals(set_goals_prompt())
            elif choice == "0":
                print("Bye!")
                break
            else:
                print("Pick a number from the menu.")
        except ValueError:
            print("That needed a number. Try again.")

    
    
    
