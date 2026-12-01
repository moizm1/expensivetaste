# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 20:20:05 2026

@author: moizm
"""
import json
import os

FILE = "foods.json"

def save_foods(foods): #function for saving new foods
    with open(FILE, "w") as f: #opens the file for writing and nicknames it f for convenience while open, closes automatically (indentation)
        json.dump([vars(food) for food in foods], f) #convert each food into a dictionary with its attributes, put those in a list and dump the list into the open file as something JSON compatible

def load_foods(): # 
    if not os.path.exists(FILE):   #if the file doesnt already exist it creates an empty list
        return []
    with open(FILE) as f: #opens the file for reading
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

    def portion_values(self, amount): #the actual marcos and price for the amount of the food that is being used
        factor = amount / self.label_serving
        return {
            "calories": self.calories * factor,
            "protein": self.protein * factor,
            "carbs": self.carbs * factor,
            "fats": self.fats * factor,
            "cost": self.container_price / self.container_amount * amount,
        }


def update_price(name, new_price): #function for updating the price of a food
    foods = load_foods() #calls the database of foods and assigns it a list named food
    for food in foods: #for all the different foods (dicts for each food) in the foods list
        if food.name == name: #checks if its in the database and if so reassigns the price
            food.container_price = new_price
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
    found_old_food = False
    for food in foods:
        if food.name == name:
            foods.remove(food)
            found_old_food = True
            break
    if not found_old_food:
        print("Food not found")
        return
    save_foods(foods)
        
    
