
# Help
```python
help(dir)
```

```
dir(...)
    dir([object]) -> list of strings

    If called without an argument, return the names in the current scope.
    Else, return an alphabetized list of names comprising (some of) the attributes
    of the given object, and of attributes reachable from it.
    If the object supplies a method named __dir__, it will be used; otherwise
    the default dir() logic is used and returns:
      for a module object: the module's attributes.
      for a class object:  its attributes, and recursively the attributes
        of its bases.
      for any other object: its attributes, its class's attributes, and
        recursively the attributes of its class's base classes.
```

```python
dir() #  return the names in the current scope.
s = 'help'
dir(s) #prints all the attributes of the string class
dir(__builtins__) # shows all the built in functions
help(str)
help(str.lower)  
```  

# Python Operators to perform different operations on variables.
```python
x=5
y=10

### Arithmetic Operators:
x + y #addition
x - y #Substraction
x * y #Multiplication
x / y #Division
x % y #Modulus

### Assignment Operators:
x = 1
x += 1
x -= 1
x *= 1

### Comparison Operator:
x == y
x != y # '!\\=' 
x > y
x < y

### Logical Operator:
x< 5 and x < 10
x < 5 or x > 4
not(x< 5 and x < 10)
 
### Identity Operator:
x=[1,2,3]
y=x.copy() # makes a shallow copy, works for simple array
x is y #output :False but x == y output is True
print(f' id of x {id(x)},  id of y: {id(y)}') # id's will be different

x=[1,2,3]
y=x
x is y # true,as x and y have the same id
print(f' id of x {id(x)},  id of y: {id(y)}') # x and y will have same id's

### Membership Operator:
x in y #output :False but x == y output is True, x is y is True
x not in y
1 in y # true
```

### copy and deepcopy
```python
import copy
x=[1,2,3]
#shallow copy
y=copy.copy(x) # makes a shallow copy, works for simple array

#deepcopy
# Dictionary of strings and ints
wordsDict = {
    "Hello": 56,
    "at" : 23 ,
    "test" : 43,
    "this" : 43,
    "who" : [56, 34, 44]
    }

otherDict = copy.deepcopy(wordsDict)

# Modify the contents of list object in deep copied dictionary will 
# have no impact on original dictionary because its a deep copy.
# Notice that the otherDict['who'] is  modified and 100 added to it
# {'Hello': 56, 'at': 23, 'test': 43, 'this': 43, 'who': [56, 34, 44, 100]}
otherDict["who"].append(100) 

# Notice that the wordsDict['who'] is not modified
# {'Hello': 56, 'at': 23, 'test': 43, 'this': 43, 'who': [56, 34, 44]}
```

# Modules in python

### Built-in Modules
There are several built-in modules in Python. We can directly use the built-in methods without importing its modules,
if they are available in global namespace. Example map, filter, str etc.

```python
#Get all the builtins in Python
dir(__builtins__)
```

Some built-in methods are need to be imported like time, datetime etc.
```python
import time
time.sleep(5)

import sys
# Find out all the sys built in modules
sys.builtin_module_names

#Find out where sys is located
sys.prefix

### Using the dir() Function
# We can use dir() built-in function to list all the function names (or variable names) in a module. 

import time
dir(time)
help(time.sleep)
```

# Further Reading

Once you're comfortable with the basics above, these handbook guides go deeper:

- [Object-Oriented Programming in Python 3](../handbook/python_oop.md): classes, inheritance, dunder methods, dataclasses, and interview questions
- [Python Design Patterns](../handbook/python_design_patterns.md): the 20 patterns you'll meet most often, written the Pythonic way
- [Design Patterns Built Into the Standard Library](../handbook/python_stdlib_patterns.md): how `functools`, `contextlib`, `itertools`, `abc` and `dataclasses` implement patterns, with from-scratch versions
