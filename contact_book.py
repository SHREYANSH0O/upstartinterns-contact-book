"""Menu-driven contact book stored as JSON between runs."""

import json
from pathlib import Path
from uuid import uuid4


def load_contacts(path: Path) -> list[dict[str, str]]:
    """Load contacts; a missing or malformed file starts with an empty book."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(data, list):
        return []
    return [
        item for item in data
        if isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("name"), str)
    ]


def save_contacts(path: Path, contacts: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps(contacts, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(path)


def search_contacts(contacts: list[dict[str, str]], query: str) -> list[dict[str, str]]:
    query = query.strip().casefold()
    if not query:
        return []
    return [contact for contact in contacts if query in contact["name"].casefold()]


def add_contact(contacts: list[dict[str, str]], name: str, phone: str, email: str) -> dict[str, str]:
    name = name.strip()
    if not name:
        raise ValueError("Name cannot be empty.")
    contact = {"id": uuid4().hex[:8], "name": name, "phone": phone.strip(), "email": email.strip()}
    contacts.append(contact)
    return contact


def update_contact(contact: dict[str, str], name: str, phone: str, email: str) -> None:
    name = name.strip()
    if not name:
        raise ValueError("Name cannot be empty.")
    contact.update(name=name, phone=phone.strip(), email=email.strip())


def choose_contact(contacts: list[dict[str, str]], matches: list[dict[str, str]]) -> dict[str, str] | None:
    if not matches:
        print("No matching contact.")
        return None
    for index, contact in enumerate(matches, 1):
        print(f"{index}. {contact['name']} — {contact['phone']} — {contact['email']}")
    if len(matches) == 1:
        return matches[0]
    try:
        index = int(input("Choose a number: "))
    except ValueError:
        print("Please enter a number from the list.")
        return None
    return matches[index - 1] if 1 <= index <= len(matches) else None


def main() -> None:
    path = Path(input("JSON file [contacts.json]: ").strip() or "contacts.json")
    contacts = load_contacts(path)
    while True:
        print("\n1. Add  2. List  3. Search  4. Edit  5. Delete  6. Quit")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                contact = add_contact(contacts, input("Name: "), input("Phone: "), input("Email: "))
                save_contacts(path, contacts)
                print(f"Added {contact['name']}.")
            elif choice == "2":
                if contacts:
                    for contact in contacts:
                        print(f"{contact['name']} — {contact.get('phone', '')} — {contact.get('email', '')}")
                else:
                    print("The contact book is empty.")
            elif choice == "3":
                choose_contact(contacts, search_contacts(contacts, input("Name contains: ")))
            elif choice == "4":
                contact = choose_contact(contacts, search_contacts(contacts, input("Find name: ")))
                if contact:
                    update_contact(contact, input(f"Name [{contact['name']}]: ") or contact['name'],
                                    input(f"Phone [{contact.get('phone', '')}]: ") or contact.get('phone', ''),
                                    input(f"Email [{contact.get('email', '')}]: ") or contact.get('email', ''))
                    save_contacts(path, contacts)
                    print("Contact updated.")
            elif choice == "5":
                contact = choose_contact(contacts, search_contacts(contacts, input("Find name: ")))
                if contact and input(f"Delete {contact['name']}? (y/N): ").strip().casefold() == "y":
                    contacts.remove(contact)
                    save_contacts(path, contacts)
                    print("Contact deleted.")
            elif choice == "6":
                break
            else:
                print("Choose a number from 1 to 6.")
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()
