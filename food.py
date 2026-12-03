# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 20:20:05 2026

@author: moizm
"""
import json
import os

FOODFILE = "foods.json"

def save_foods(foods): #function for saving new foods
    with open(FOODFILE, "w") as f: #opens the file for writing and nicknames it f for convenience while open, closes automatically (indentation)
        json.dump([vars(food) for food in foods], f) #convert each food into a dictionary with its attributes, put those in a list and dump the list into the open file as something JSON compatible

def load_foods(): # 
    if not os.path.exists(FOODFILE):   #if the file doesnt already exist it creates an empty list
        return []
    with open(FOODFILE) as f: #opens the file for reading
        data = json.load(f) #converts the list in the JSON file back into python dict
    return [Food(**item) for item in data] #converts the dict saved in data back into food items, the append item takes each item and adds it to the end of the list which is defining the food: Food(arg1, arg2, ...)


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

#plan day function
'''
A function that takes the foods that are eaten that day and list the names, amounts, and prices potentially individual macros
sums all of the values of each food and shows daily totals
Should be able to add and remove foods from the day without affecting the JSON
shows progress towards goal for budget, and macros but should be able to be above or below target
save basic data for days in JSON to look back on the week/month
final stages should just be a dropdown and then enter the portion to log foods
'''
#call the function to add, remove, or check daily totals for foods
#prompt the user for what they want to do
#if total just print the total for the day
#call the saved foods from JSON
#prompt the food that the action needs to be done to
#for adding the food, prompt for the amount and search list for food that matches the name
#add food with portion values from prompt to the total
#for removing the food we need a way to know how much the portion was that was added to remove that from the total
#likely keep a log of what foods are contributing what so removing and looking back is easier
#save the budget for the day and calories and proteins other macros can be saved or not not very relevant after that day

LOGFILE = "logs.json"

def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f)

def load_log():
    if not os.path.exists(LOG_FILE):
        return {}
    with open(LOG_FILE) as f:
        return json.load(f)
    
def log_food(name, amount):
    new_log = get_food(name).portion_values(amount)
    add = {name : name, amount : amount}
    new_log.(add)
