from pydantic import BaseModel, EmailStr, Field, field_validator, ValidationError
import json


class Address(BaseModel):
    city: str
    street: str
    house_number: int = Field(..., gt=0, description="House number must be positive")

    @field_validator('city')
    def city_min_length(cls, value):
        if len(value.strip()) < 2:
            raise ValueError('City name must be at least 2 characters long')
        return value

    @field_validator('street')
    def street_min_length(cls, value):
        if len(value.strip()) < 3:
            raise ValueError('Street name must be at least 3 characters long')
        return value


class User(BaseModel):
    name: str
    age: int = Field(..., ge=0, le=120)
    email: EmailStr
    is_employed: bool
    address: Address

    @field_validator('name')
    def name_only_letters(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError('Name must contain only letters and spaces')
        if len(value.strip()) < 2:
            raise ValueError('Name must be at least 2 characters long')
        return value


def register_user(json_input: str) -> str:
    try:
        user = User.model_validate_json(json_input)

        if user.is_employed and not (18 <= user.age <= 65):
            return json.dumps({
                "validation_errors": [{
                    "loc": ["is_employed", "age"],
                    "msg": "Employed users must be between 18 and 65 years old",
                    "type": "value_error"
                }]
            }, indent=4)

        return json.dumps(user.model_dump(), indent=4)

    except ValidationError as e:
        return json.dumps({"validation_errors": e.errors()}, indent=4)
    except Exception as e:
        return json.dumps({"error": str(e)}, indent=4)

# Пример JSON данных для регистрации пользователя
# Валидация вернет ошибку: пользователь занят (is_employed=true),
# но возраст 70 — вне допустимого диапазона 18-65.
json_input = """{
    "name": "John Doe",
    "age": 70,
    "email": "john.doe@example.com",
    "is_employed": true,
    "address": {
        "city": "New York",
        "street": "5th Avenue",
        "house_number": 123
    }
}"""

result = register_user(json_input)
print(result)

# Успешная регистрация:
valid_json = """{
    "name": "Alla",
    "age": 30,
    "email": "alla@ukr.net",
    "is_employed": true,
    "address": {
        "city": "Kyiv",
        "street": "Mazepy",
        "house_number": 10
    }
}"""
print(register_user(valid_json))

