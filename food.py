# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 20:20:05 2026

@author: moizm
"""

'''
create a database for foods
get the calories, protein, carbs, fats (likely per serving) and the price of the item
Make the price mutable for the future
Probably reevaluate the macronutrients so they are given in a per container or an actual serving that I would eat rather than what is on the packaging and price follows that of course
be able to add new foods and change things whenever I need to
once foods are added I need a way to make them a per day thing to sum up the calories, macronutirents, and prices and also be able to mix and match things whenever it cant just be a one time thing
Ideally it has a graphical user interface after so I dont have to type everything in a prompt but that is not so essential
store atleast the past seven days worth of food and budget information, maybe upload it somewhere
'''
 #function that can be called when the user would like to add a new food to the database
 #querys the user for a name, a specifications about the food
 #assigns members to the object fo class food
 #methods for reassigning the members of the objects
 
 #function that adds or removes an item from the days log
 #calculate the sum of all of the categories of the added foods that day
 
class Food:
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

bagel = Food("original bagels", 2.24, 6, 1, 210, 8, 41, 1.5)
print(bagel.portion_values(6))
