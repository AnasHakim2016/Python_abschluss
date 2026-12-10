from dataclasses import dataclass

@dataclass
class Student:
    name: str
    age: int
    grade: float

student = Student("Alice", 20, 85.5)

print(student.name)
