# print("Hello", "Word")
# print("One", "two","three")
# print("One", "two", sep="-")
# print("Hello",end="!")

# 
# print("Hello" , name)

# age = int(input("Enter Your age: "))
# height = float(input("Enter Your height: "))
# name = input("Please enter your name:")

# print("You are " + name + " and your age is " + str(age) + " and your height is " + str(height))


# item1 = int(input("Enter item 1: "))
# item2 = int(input("Enter item 2: "))
# item3 = int(input("Enter item 3: "))


# total = (item1 * 2 
#          + item2 * 3 
#          + item3 * 4)

# print("Total is: " + str(total))




# name = "umang"
# print(f"Name is: {name}",end="!\n")

# pi = 3.14159
# print(f"Value of pi is: {pi:.2f}")


# number = 1234567890
# print(f"Formatted number: {number:,d}")

# number2 = 123456
# print(f"Formatted number with leading zeros: {number2:,.2f}")

# numbner3 = 12345
# print(f"Formatted number with leading zeros: {numbner3:%}")



name = "Umang"
height = 2.333

s = "Name: {0},height: {1:.2f}".format(name,height)
print(s)