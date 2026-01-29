from events import get_local_events
import streamlit as st
import pandas as pd
from fpdf import FPDF
from datetime import timedelta
from weather import get_weather
from places import get_coordinates, get_places

def generate_itinerary(places, start_date, end_date):
    days = (end_date - start_date).days + 1
    itinerary = {}
    times = ["Morning", "Afternoon", "Evening"]

    # Initializes an empty list for each travel date.
    for i in range(days):
        date = (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
        itinerary[date] = []

    total_slots = days * len(times)
    # Only assign places up to the number of available slots
    for i, place in enumerate(places[:total_slots]):

    # distributes places across days and time slots.
        day_index = i % days
        time_slot = times[(i // days) % len(times)]
        date = (start_date + timedelta(days=day_index)).strftime("%Y-%m-%d")
        itinerary[date].append((time_slot, place["name"]))

    # Fill empty slots with "No place scheduled"
    for date in itinerary:
        assigned_times = [t for t, _ in itinerary[date]]
        for t in times:
            if t not in assigned_times:
                itinerary[date].append((t, "No place scheduled"))

        # Sort time slots in proper order
        itinerary[date] = sorted(itinerary[date], key=lambda x: times.index(x[0]))

    return itinerary

# API Keys
WEATHER_API_KEY = "a236f7f07b0307c5169522cc3b94eba6"
TRIPMAP_API_KEY = "5ae2e3f221c38a28845f05b6ce0e11e55ebb25673c483bc4872890a3"

INTEREST_KIND_MAP = {
    "Nature": ["natural", "parks", "gardens"],
    "Food": ["foods", "restaurants", "catering"],
    "History": ["historic", "architecture", "cultural", "monuments"],
    "Adventure": ["sport", "amusements", "hiking", "climbing"],
    "Nightlife": ["nightclubs", "bars", "adult"],
    "Shopping": ["shops", "malls", "shopping"]
}

# Streamlit UI
st.set_page_config(page_title="WanderAI - Travel Companion", layout="centered")
st.title("🧳 WanderAI - Your AI-Powered Travel Companion")
st.subheader("Plan your trip smartly using AI!")

# Inputs
destination = st.text_input("Enter your destination city")
start_date = st.date_input("Start Date")
end_date = st.date_input("End Date")
budget = st.slider("Select your budget (₹)", 5000, 100000, 25000)
interests = st.multiselect(
    "Choose your interests",
    ["Nature", "Food", "History", "Adventure", "Nightlife", "Shopping"]
)

if st.button("Plan My Trip"):
    st.success(f"Planning your trip to **{destination}** from {start_date} to {end_date} under ₹{budget}... 🧠")

    weather = get_weather(destination, WEATHER_API_KEY)

# Displays weather info.

    if weather:
        st.subheader("🌤️ Current Weather Forecast")
        st.write(f"**{weather['description']}**, {weather['temperature']}°C (Feels like {weather['feels_like']}°C)")
        st.write(f"💧 Humidity: {weather['humidity']}% | 🌬️ Wind Speed: {weather['wind_speed']} m/s")
    else:
        st.error("Couldn't fetch weather data.")

# Gets coordinates and nearby points of interest.

    lat, lon = get_coordinates(destination, TRIPMAP_API_KEY)
    if lat and lon:
        st.subheader("📍 Suggested Places Based on Your Interests")
        places = get_places(lat, lon, TRIPMAP_API_KEY, limit=50)

        if places:
            matched = []

# Maps user interests to place types.

            selected_kinds = []
            for interest in interests:
                selected_kinds.extend(INTEREST_KIND_MAP.get(interest, []))

# Filters only relevant places.

            for place in places:
                kinds = place.get("kinds", "")
                if any(kind in kinds for kind in selected_kinds):
                    matched.append(place)

# Cleans data — removes unnamed entries.

            final_places = matched if matched else places[:30]

# Filter places with valid names only
            final_places = [p for p in final_places if p.get("name") and p.get("name").strip()]

            if matched:
                st.success(f"Found {len(matched)} places matching your interests!")
            else:
                st.info("No places matched your selected interests. Showing general recommendations:")

            if len(final_places) < ((end_date - start_date).days + 1) * 3:
                st.warning(f"Only {len(final_places)} places available for your trip duration. Some days may be sparse.")

            for place in final_places[:10]:
                st.write(f"• {place.get('name', 'Unknown')}")

# Generates the actual day-by-day itinerary.

            itinerary = generate_itinerary(final_places, start_date, end_date)

# Displays trip plan.
            st.subheader("🗓️ Your Personalized Itinerary")
            for day, activities in itinerary.items():
                st.markdown(f"**{day}**")
                for time, place_name in activities:
                    st.write(f"- {time}: {place_name}")

            # Export Section
            export_data = []
            for day, activities in itinerary.items():
                for time, place_name in activities:
                    export_data.append({"Date": day, "Time": time, "Place": place_name})

            df = pd.DataFrame(export_data)

            # CSV download
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Itinerary as CSV",
                data=csv,
                file_name=f"{destination}_itinerary.csv",
                mime="text/csv",
            )

            # PDF download
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            pdf.cell(200, 10, txt=f"Itinerary for {destination}", ln=True, align='C')
            pdf.ln(10)

            for day, activities in itinerary.items():
                pdf.set_font("Arial", "B", size=12)
                pdf.cell(200, 10, txt=day, ln=True)
                pdf.set_font("Arial", size=12)
                for time, place_name in activities:
                    pdf.cell(200, 10, txt=f"{time}: {place_name}", ln=True)
                pdf.ln(5)

            pdf_output = f"{destination}_itinerary.pdf"
            pdf.output(pdf_output)

            with open(pdf_output, "rb") as f:
                st.download_button(
                    label="📄 Download Itinerary as PDF",
                    data=f,
                    file_name=pdf_output,
                    mime="application/pdf",
                )
            
        else:
            st.warning("No places found.")
    else:
        st.error("Could not find coordinates for the city.")

# Real-Time Local Events
st.subheader("🎉 Local Events During Your Trip")
events = get_local_events(destination, start_date, end_date, "3Y3PXBQWB2OPZADQOK")

if events:
    for event in events[:5]:  # Show only top 5
        st.write(f"**{event['name']}**")
        st.write(f"📍 {event['venue']}")
        st.write(f"🕒 {event['start']}")
        st.markdown("---")
else:
    st.info("No local events found for your dates.")
