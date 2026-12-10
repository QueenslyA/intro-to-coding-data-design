#Random Password Generator - Second Version
#Built on my first draft: same steps, now with a menu and saved configurations

#Step 1: Import the random library
import random

#Step 2: Create the characters the password can be made of
capital_letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
Small_letters = "abcdefghijklmnopqrstuvwxyz"
numbers = "0123456789"
symbols = "!@#$%&*()-_=+?^"

#Each character type has a name (used in the configurations) and its characters
characters_of = {
    "uppercase": capital_letters,
    "lowercase": Small_letters,
    "numbers": numbers,
    "symbols": symbols,
}
type_keys = ["uppercase", "lowercase", "numbers", "symbols"]


#Step 3: Small helper functions that ask the user and check the answer
def ask_number(question, low, high):
    #Keep asking until the user types a whole number between low and high
    #(this is my old "while length < 4 or length > 50" check, now reusable)
    text = input(question)
    while not text.isdigit() or int(text) < low or int(text) > high:
        print(f"  Sorry, please choose a whole number between {low} and {high}.")
        text = input(question)
    return int(text)


def ask_yes_no(question):
    #Keep asking until the user types yes or no, then return that word
    answer = input(question + " (yes/no): ").lower()
    while answer != "yes" and answer != "no":
        print("  Please type yes or no.")
        answer = input(question + " (yes/no): ").lower()
    return answer


def ask_name(configurations):
    #The name must not be empty, not too long and not used yet
    name = input("Name of the configuration (max. 15 characters): ")
    while name == "" or len(name) > 15 or name in configurations:
        if name == "":
            print("  The name cannot be empty.")
        elif len(name) > 15:
            print("  The name is too long (max. 15 characters).")
        else:
            print("  That name already exists. Please choose another one.")
        name = input("Name of the configuration (max. 15 characters): ")
    return name


def has_any_type(configuration):
    #True if at least one character type is switched on
    for key in type_keys:
        if configuration[key] == "yes":
            return True
    return False


#Step 4: One function for each menu option
def create_configuration(configurations):
    print("\n--- Create a new configuration ---")
    name = ask_name(configurations)
    length = ask_number("How long should your password be (4 to 50)? ", 4, 50)

    #Start with every type "no", then ask until at least one type is "yes"
    configuration = {
        "length": length,
        "uppercase": "no",
        "lowercase": "no",
        "numbers": "no",
        "symbols": "no",
    }
    while not has_any_type(configuration):
        configuration["uppercase"] = ask_yes_no("Include uppercase letters (A-Z)?")
        configuration["lowercase"] = ask_yes_no("Include lowercase letters (a-z)?")
        configuration["numbers"] = ask_yes_no("Include numbers (0-9)?")
        configuration["symbols"] = ask_yes_no("Include symbols (!@#...)?")
        if not has_any_type(configuration):
            print("  You must choose at least one character type. Try again.")

    configurations[name] = configuration
    print(f"Configuration '{name}' was saved.")


def show_configurations(configurations):
    print("\n--- Saved configurations ---")
    if len(configurations) == 0:
        print("No configurations saved yet.")
        return

    print(f"{'No.':<5}{'Name':<17}{'Length':<8}{'Upper':<7}{'Lower':<7}{'Numbers':<9}{'Symbols':<8}")
    print("-" * 61)
    position = 1
    for name in configurations:
        config = configurations[name]
        print(
            f"{position:<5}{name:<17}{config['length']:<8}"
            f"{config['uppercase']:<7}{config['lowercase']:<7}"
            f"{config['numbers']:<9}{config['symbols']:<8}"
        )
        position += 1


def choose_configuration(configurations, action):
    #Show the list, let the user pick a number, return the name of that configuration
    if len(configurations) == 0:
        print("\nThere are no configurations yet. Please create one first.")
        return None

    show_configurations(configurations)
    choice = ask_number(f"Enter the number of the configuration to {action}: ", 1, len(configurations))

    position = 1
    for name in configurations:
        if position == choice:
            return name
        position += 1


def generate_password(configuration):
    #Put together all characters this configuration allows (my old "all_characters")
    all_characters = ""
    for key in type_keys:
        if configuration[key] == "yes":
            all_characters = all_characters + characters_of[key]

    #Generate the password, and start again if a chosen type is missing
    all_types_present = False
    password = ""
    while not all_types_present:
        password = ""
        for i in range(configuration["length"]):
            position = random.randint(0, len(all_characters) - 1)
            password = password + all_characters[position]

        all_types_present = True
        for key in type_keys:
            if configuration[key] == "yes":
                found = False
                for letter in password:
                    if letter in characters_of[key]:
                        found = True
                if not found:
                    all_types_present = False

    return password


def generate_passwords(configurations):
    print("\n--- Generate passwords ---")
    name = choose_configuration(configurations, "use")
    if name is None:
        return

    #Same idea as my first draft: keep going while again == "yes"
    again = "yes"
    count = 0
    while again == "yes":
        count += 1
        print(f"  Password {count}: {generate_password(configurations[name])}")
        again = ask_yes_no("Generate another password with this configuration?")


def edit_configuration(configurations):
    print("\n--- Edit a configuration ---")
    name = choose_configuration(configurations, "edit")
    if name is None:
        return

    config = configurations[name]

    print("\nWhich field do you want to change?")
    print("  1. Name")
    print("  2. Length")
    print("  3. Uppercase letters")
    print("  4. Lowercase letters")
    print("  5. Numbers")
    print("  6. Symbols")
    field = ask_number("Enter 1-6: ", 1, 6)

    if field == 1:
        new_name = ask_name(configurations)
        configurations[new_name] = config   #save under the new name ...
        del configurations[name]            #... and remove the old name
    elif field == 2:
        config["length"] = ask_number("New length (4 to 50): ", 4, 50)
    else:
        key = type_keys[field - 3]          #field 3 -> "uppercase", 4 -> "lowercase", ...
        old_value = config[key]
        config[key] = ask_yes_no(f"Include {key}?")
        if not has_any_type(config):
            config[key] = old_value         #undo: at least one type must stay "yes"
            print("  At least one character type must stay on. Nothing was changed.")
            return

    print("Configuration updated.")


def delete_configuration(configurations):
    print("\n--- Delete a configuration ---")
    name = choose_configuration(configurations, "delete")
    if name is None:
        return

    if ask_yes_no(f"Do you really want to delete '{name}'?") == "yes":
        del configurations[name]
        print(f"Configuration '{name}' was deleted.")
    else:
        print("Nothing was deleted.")


#Step 5: The main program (only runs when this file is started directly)
if __name__ == "__main__":
    #A ready-to-use configuration, so the user can start right away
    configurations = {
        "Default": {
            "length": 12,
            "uppercase": "yes",
            "lowercase": "yes",
            "numbers": "yes",
            "symbols": "yes",
        }
    }

    print("Welcome to the Random Password Generator!")
    print("A configuration is a saved set of password rules,")
    print("for example: 'Pin' = 6 characters, numbers only.")

    choice = 0
    while choice != 6:
        print("\n------------- MENU -------------")
        print("  1. Create a new configuration")
        print("  2. Show all configurations")
        print("  3. Generate passwords")
        print("  4. Edit a configuration")
        print("  5. Delete a configuration")
        print("  6. Exit")
        print("--------------------------------")
        choice = ask_number("Choose an option (1-6): ", 1, 6)

        if choice == 1:
            create_configuration(configurations)
        elif choice == 2:
            show_configurations(configurations)
        elif choice == 3:
            generate_passwords(configurations)
        elif choice == 4:
            edit_configuration(configurations)
        elif choice == 5:
            delete_configuration(configurations)

    print("\nThank you for using the Password Generator. Goodbye!")
