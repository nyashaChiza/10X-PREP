from abc import ABC, abstractmethod

class Transport(ABC):
    _registry = {}
    @abstractmethod
    def send(self, to:str, message:str):
        pass


def register(transport:str):
    def decorator(cls):
        Transport._registry[transport] = cls
        return cls
    return decorator

@register('Email')
class Email(Transport):
    def send(self, to:str, message:str):
        print(f"Sending email to {to}: {message}")

@register('SMS')
class SMS(Transport):
    def send(self, to:str, message:str):
        print(f"Sending SMS to {to}: {message}")

@register('WhatsApp')
class Whatsapp(Transport):
    def send(self, to:str, message:str):
        print(f"Sending WhatsApp message to {to}: {message}")

@register('Fax')
class Fax(Transport):
    def send(self, to:str, message:str):
        print(f"Sending fax message to {to}: {message}")

def send_message(transport_type:str, to:str, message:str):
    is_valid_transport = transport_type in Transport._registry
    if not is_valid_transport:
        raise ValueError(f'{transport_type} is not a valid transport type')

    Transport._registry[transport_type]().send(to, message)




send_message('Email', 'user@example.com', 'Hello, this is an email!')
send_message('SMS', '+1234567890', 'Hello, this is an SMS!')
send_message('WhatsApp', '+1234567890', 'Hello, this is a WhatsApp message!')
send_message('Fax', '+1234567890', 'Hello, this is a fax message!')