# names = ["Umang","Dhruv","Ronit","Jay"]
# print(' '.join(names))
# print(','.join(names))
# print('\n'.join(names))
# print('-'.join(names))
# print(''.join(names))


L=[1,2,2,3]
L2 = [5,4]

L.append(6)
print("append" , L)
last_item = L.pop()
print("Pop",L)
index = L.index(2)
print("Index",index)
count = L.count(2)
print("Count",count)
L.extend(L2)
print("extend",L)
combinedList = L + L2
print("Combined List",combinedList)

L.insert(2, 10)
print("insert",L)
L.remove(3)
print("REmove" , L)
L.pop(4)
print("Pop ",L)


Birds_Count = {"Kea": 43,"Weka":23,"Kiwi":54}
print(Birds_Count.keys)
print(Birds_Count.values)