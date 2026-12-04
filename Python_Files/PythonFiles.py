# data = open("Python_Files/junk.txt", "r")
# for line in data:   
#     print(line[0:-1])
# data.close()

# data =  open("Python_Files/junk.txt", "r")
# lines = data.readlines()
# for line in lines:  
#     print(line[0:-1])
# data.close()

# with open("Python_Files/junk.txt", "r") as data:
#     for line in data:
#         print(line[0:3])


# infile = open("Python_Files/mean_temprature.txt", "r")
# mean_temps = []
# for line in infile:
#     data = line.split(' ')
#     mean_temp = float(data[3])
#     mean_temps.append(mean_temp)
# print(max(mean_temps))
# infile.close()


# with open("Python_Files/christchurch_sunshine.csv", "r") as file:
#     line = file.readline()
#     while line and line.strip():
#         line = file.readline()
#     file.readline()
#     file.readline()

#     for line in file:
#         if not line.strip():
#             break
#         data = line.strip().split(',')
#         date = data[1]
#         print(int(date[4:6]),int(date[6:8]),float(data[3]))
#         # print(int(date[4:6]),int(date[6:8]),int(date[0:4]),float(data[3]))


# def process_data_line(line):
#     fields = line.strip().split(',')
#     date = fields[1]
#     month = int(date[4:6])
#     day = int(date[6:8])
#     sushine_hours = float(fields[3])
#     print(month, day, sushine_hours)

# with open("Python_Files/christchurch_sunshine.csv", "r") as file:
#     line = file.readline()
#     while line and line.strip():
#         line = file.readline()
#     file.readline()
#     file.readline()

#     for line in file:
#         if not line.strip():
#             break
#         process_data_line(line)


# lines = ["First line", "Second line", "Third line"]
# with open("Python_Files/write_newlines.txt", "w", encoding="utf-8") as file:
#         file.writelines(lines)


# lines = ["First line\n", "Second line\n", "Third line\n"]
# with open("Python_Files/write_newlines.txt", "w", encoding="utf-8") as file:
#         file.writelines(lines)


# data =  open("Python_Files/christchurch_sunshine.csv", "r")
# lines = data.readlines()

# with open("Python_Files/sunshine_output.txt", "w", encoding="utf-8") as file:
#     file.write("Month, Day, Sunshine Hours\n")
#     for line in lines[7:]:
#         if line.strip() == "":
#             break
#         fields = line.strip().split(',')
#         date = fields[1]
#         month = int(date[4:6])
#         day = int(date[6:8])
#         sunshine_hours = float(fields[3])
#         file.write(f"{month}, {day}, {sunshine_hours: .3f}\n")


# with open("Python_Files/demo_file.txt", "r") as file:
#     line = file.readlines()

# print("Line Count:",len(line))
# print("First Line:",line[0].strip())

# with open("Python_Files/demo_file.txt", "r", encoding="utf-8") as file:
#     lines = file.readlines()

# for line in lines[:5]:
#     print(line.rstrip())

# fairy_count = 0
# for line in lines:
#     if "fairy" in line.lower():
#         fairy_count += 1

# print(f"Fairy line count: {fairy_count}")

# with open("Python_Files/summary.txt", "w", encoding="utf-8") as file:
#     file.write(f"{fairy_count}\n")


group_A = {"Ana", "Ben"}
group_B = {"Ben", "Chen"}

print(group_A.intersection(group_B))
