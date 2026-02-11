from dataclasses import dataclass

@dataclass
class Product:
    name: str
    category: str
    price_range: str
    description: str

    def to_tuple(self):
        return (self.name, self.category, self.price_range, self.description)
