temperature = input("Please Input Temperature:")

def ConvertToCelsius(temp):
    return (temp - 32) * 5 / 9

def ConvertToFahrenheit(temp):
    return (temp * 1.8) + 32

isFahrenheit = temperature.upper().find("F", 0, 1) == 0 
isCelsius = temperature.upper().find("C", 0, 1) == 0 

temp = float(temperature[1:len(temperature)])

if isFahrenheit:
    convertedTemp = ConvertToCelsius(temp)
    print(f"{temperature} degrees Fahrenheit is: {convertedTemp:.2f} degrees Celsius")
elif isCelsius:
    convertedTemp = ConvertToFahrenheit(temp)
    print(f"{temperature} degrees Celsius is: {convertedTemp:.2f} degrees Fahrenheit")
else:
    print("Invalid Input, Please enter temperature with the correct 'C' or 'F' prefix")