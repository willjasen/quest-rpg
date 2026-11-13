"""Encounter names from the archived Quest Monster Pack JPEG basenames."""

# The 4.4.1 client loads graphics/monsters/level<character level>/<name>.jpg.
# Preserve archive spelling, spaces, and case.
MONSTERS_BY_LEVEL = {
    1: (
        "Arana", "Baby Bear", "Baby Gargoyle", "Chick", "Dragonfly", "Earthworm", "Fawn",
        "Giant Rat", "Large Snake", "Mushroom", "Praying Mantis", "Raccoon", "Salamander",
        "Scorpion", "Slime", "Squirrel", "Venus Flytrap", "Wasp",
    ),
    2: (
        "Anaconda", "Baboon", "Baby Cougar", "Black Bear", "Dwarf", "Evil Cat", "Ghoul", "Gnoll",
        "Gnome", "Goblin", "Gremlin", "Imp", "Lesser Demon", "Lion Cub", "Smeagol", "Squig",
        "Swarm of Bats", "Thief", "Tiger Cub", "Troll", "Ungoliant", "Warrior", "Wild Dog",
        "Wizard",
    ),
    3: (
        "Battle Angel", "Beholder", "Dark Mage", "Dragon", "Drow", "Dryad", "Griffin", "Halfling",
        "Ki-Rin", "Large Hawk", "Mad Troll", "Ogre", "Orc", "Orc Giant", "Small Gnome",
        "Storm Giant", "Wandering Dwarf", "Wyvern",
    ),
    4: (
        "4-headed-lion", "Bezerker", "Chimera", "Crossbow Sniper", "Demon", "Earth Elemental",
        "Executioner", "Fire Elemental", "Inferno Mage", "Mummy", "Nazgul", "Pharoah",
        "Skeleton Warrior", "Sphinx", "Stone Golem", "Wurm", "Zombie",
    ),
    5: (
        "Amazon", "Assassin", "Barbarian", "Blood Knight", "Centaur", "Ent", "Flaming Dead",
        "Giant Goul", "Greater Demon", "Greater Knight", "Greater Skeleton", "Greater Zombie",
        "Kenku", "Mad Guard", "Mutant", "Undead Draconian", "Undead Mage", "Wicked Witch",
    ),
    6: (
        "Behemoth", "Cerberus", "Dark Elder", "Death Knight", "Demon Spawn", "Demon Sword", "Drow",
        "Drow Priest", "Gargoyal", "Hell Servant", "Iron Golem", "Lloth", "Mad Fool", "Mercenary",
        "Necromancer", "Poltergeist", "Shadow", "Skeleton", "Unholy Mage",
    ),
    7: (
        "Cyclops", "Dryad", "Fishman", "Giant Balrog", "Gorgon", "Hell Spawn", "Homraid Warrior",
        "IFRIT", "LEVIATHAN", "Merman", "Minotaur", "Outsider", "Pirate", "Snake Man", "Sorceress",
        "Succubus",
    ),
    8: (
        "Blood Dragon", "Death", "Demon Knight", "Demoness", "Fire Dragon", "Firedrake",
        "Green Dragon", "Ice Demon", "Jade Dragon", "Mist Dragon", "Phoenix", "Satan",
        "Shadow Demon", "Wyrm",
    ),
}
