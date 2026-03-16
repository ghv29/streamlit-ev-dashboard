import random

import streamlit as st


def _normalize_word(value: str) -> str:
    cleaned = "".join(ch for ch in value.strip() if ch.isalpha() or ch in (" ", "-", "_"))
    cleaned = " ".join(cleaned.replace("_", " ").replace("-", " ").split())
    return cleaned.title()


def _generate_unique_hero_name(
    *,
    color: str,
    animal: str,
    lucky_number: int,
    superpower: str,
    nonce: int,
) -> str:
    """
    Generate a creative, unique hero name inspired by inputs.
    `nonce` allows regenerating a different name without changing inputs.
    """
    color_n = _normalize_word(color) or "Mystic"
    animal_n = _normalize_word(animal) or "Guardian"

    titles = [
        "Captain",
        "Doctor",
        "Agent",
        "The",
        "Ultra",
        "Nova",
        "Shadow",
        "Prime",
        "Iron",
        "Spectral",
    ]
    epithets = [
        "Sentinel",
        "Vanguard",
        "Striker",
        "Warden",
        "Phantom",
        "Oracle",
        "Tempest",
        "Crusader",
        "Nomad",
        "Titan",
    ]
    realms = [
        "Nebula",
        "Eclipse",
        "Avalon",
        "Stormfront",
        "Mirage",
        "Chronos",
        "Emberveil",
        "Skylight",
        "Nightfall",
        "Starlance",
    ]

    power_flair = {
        "Flying": ["Sky", "Wing", "Aero", "Cloud"],
        "Invisibility": ["Shade", "Veil", "Ghost", "Cloak"],
        "Super Strength": ["Might", "Forge", "Hammer", "Grit"],
        "Telepathy": ["Mind", "Psy", "Echo", "Signal"],
        "Time Control": ["Chrono", "Second", "Pulse", "Hour"],
    }

    # Stable seed per (inputs + nonce) so the same inputs yield the same hero
    seed = f"{color_n}|{animal_n}|{lucky_number}|{superpower}|{nonce}"
    rng = random.Random(seed)

    title = rng.choice(titles)
    epithet = rng.choice(epithets)
    realm = rng.choice(realms)
    flair = rng.choice(power_flair.get(superpower, ["Legend", "Apex", "Valor"]))

    # Build a name with multiple possible patterns
    patterns = [
        f"{title} {color_n} {animal_n}",
        f"{title} {animal_n} {flair}",
        f"{color_n} {animal_n}, the {realm} {epithet}",
        f"The {realm} {epithet} ({color_n} {animal_n})",
        f"{title} {realm} {animal_n}",
    ]
    base = rng.choice(patterns)

    # Add an identity tag to make it feel “unique” but still readable
    tag = rng.randint(10, 99) * (lucky_number % 9 + 1)
    return f"{base} #{tag}"


def main() -> None:
    st.title("🦸 Superhero Name Generator")
    st.write(
        "Create your own unique superhero identity by choosing your favorite color, "
        "animal, lucky number, and a powerful superpower."
    )

    st.divider()
    st.subheader("Step 1: Tell us about your hero")

    # User inputs
    favorite_color = st.text_input("Favorite color", placeholder="e.g. Crimson")
    favorite_animal = st.text_input("Favorite animal", placeholder="e.g. Falcon")

    lucky_number = st.number_input(
        "Lucky number",
        min_value=1,
        max_value=9999,
        value=7,
        step=1,
    )

    superpowers = [
        "Flying",
        "Invisibility",
        "Super Strength",
        "Telepathy",
        "Time Control",
    ]
    chosen_power = st.selectbox("Choose your superpower", superpowers, index=0)

    st.caption(
        "Tip: Try different combinations to discover the ultimate superhero persona!"
    )

    st.divider()
    st.subheader("Your Superhero Profile")

    has_basic_info = bool(favorite_color.strip()) and bool(favorite_animal.strip())

    if has_basic_info:
        if "hero_nonce" not in st.session_state:
            st.session_state.hero_nonce = 0

        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("Regenerate Superhero Name"):
                st.session_state.hero_nonce += 1
        with col_b:
            st.caption("Click to get a new unique name for the same inputs.")

        hero_name = _generate_unique_hero_name(
            color=favorite_color,
            animal=favorite_animal,
            lucky_number=int(lucky_number),
            superpower=chosen_power,
            nonce=int(st.session_state.hero_nonce),
        )

        st.header(hero_name)
        st.write(f"**Primary Superpower:** {chosen_power}")

        # Simple mottos keyed loosely by power
        mottos_by_power = {
            "Flying": "Above the clouds, beyond all limits.",
            "Invisibility": "Unseen, unheard, unstoppable.",
            "Super Strength": "Lifting the world, one hero at a time.",
            "Telepathy": "Every mind is a story worth hearing.",
            "Time Control": "Guarding every second of tomorrow.",
        }
        motto = mottos_by_power.get(
            chosen_power, "Justice never sleeps when I'm on watch."
        )

        st.markdown(f"**Superhero Motto:** _“{motto}”_")
    else:
        st.info("Fill in your favorite color and animal to reveal your superhero name!")

    st.divider()
    st.subheader("Epic Catchphrase")

    catchphrases = [
        "Evil beware, for I have arrived!",
        "By the power of courage, I rise!",
        "In the darkest night, my light will shine!",
        "No fear, no limits, only justice!",
        "When chaos calls, I answer!",
    ]

    if st.button("Generate Random Superhero Catchphrase"):
        catchphrase = random.choice(catchphrases)
        st.success(f"💬 {catchphrase}")


if __name__ == "__main__":
    main()

