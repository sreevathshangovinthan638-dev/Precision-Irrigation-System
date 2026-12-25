from contextlib import closing

farm = True
from dashboard import *
import requests, math, time, threading

start("Irrigation planner" if farm else "Safety monitor")
st.warning(
    "Software simulation only · no physical outputs, emergency dispatch or certified protection. All thresholds are fictional."
)
topic = "demo/irrigation" if farm else "demo/safety"


@st.cache_resource
def listener():
    import paho.mqtt.client as mqtt

    state = {}
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    def receive(client, userdata, message):
        try:
            data = json.loads(message.payload[:2048])
            if not message.retain and isinstance(data, dict):
                state["sample"] = (time.monotonic(), data)
        except ValueError:
            pass

    client.on_message = receive
    client.on_connect = lambda c, *args: c.subscribe(topic)
    client.connect_async("127.0.0.1", 1883)
    client.loop_start()
    return client, state


if farm:
    from forecast import train

    models, results, n = st.cache_resource(train)()
    st.caption(f"Field benchmark · {n} consecutive pairs · held-out experiment MAE")
    st.dataframe(pd.DataFrame([results]))
    crop = st.selectbox("Crop", ["Spinach", "Potato"])
    day = st.slider("Day after planting", 1, 120, 40)
    if st.button("Load Coimbatore forecast"):
        try:
            j = requests.get(
                "https://api.open-meteo.com/v1/forecast",
                params=dict(
                    latitude=11.02,
                    longitude=76.96,
                    daily="precipitation_sum",
                    timezone="Asia/Kolkata",
                    forecast_days=1,
                ),
                timeout=6,
            ).json()
            st.session_state.rain = float(j["daily"]["precipitation_sum"][0])
        except Exception:
            st.error("Forecast unavailable. Enter precipitation manually.")
    rain = st.number_input(
        "Rain today · mm (Open-Meteo or manual)", min_value=0.0, key="rain"
    )
    control = st.radio("Simulated pump", ["Auto", "On", "Off"], horizontal=True)
else:
    control = st.radio("Ventilation animation", ["Auto", "On", "Off"], horizontal=True)
live = st.toggle("Read localhost MQTT · " + topic)
broken = st.checkbox("Simulate sensor failure")
temperature = st.slider("Temperature °C", 0, 100, 28)
if farm:
    moisture = st.slider("Soil moisture", 0, 50, 17)
    humidity = st.slider("Humidity %", 0, 100, 60)
else:
    gas = st.slider("Gas signal · arbitrary units", 0, 100, 25)
    flame = st.checkbox("Simulated flame")


def evaluate(data, control, broken):
    def number(k, limit):
        v = float(data[k])
        if not 0 <= v <= limit:
            raise ValueError()
        return v

    try:
        if broken:
            raise ValueError()
        t = number("temperature", 100)
        if farm:
            m = number("moisture", 50)
            h = number("humidity", 100)
            prediction = float(
                models["Ridge"].predict(
                    pd.DataFrame(
                        [dict(moisture=m, day=day, potato=int(crop == "Potato"))]
                    )
                )[0]
            )
            target = (21 if crop == "Spinach" else 18) + (2 if t > 32 and h < 50 else 0)
            pump = (
                control == "On"
                or control == "Auto"
                and prediction < target
                and rain < 3
            )
            return dict(
                status="Water" if pump else "Hold",
                temperature=t,
                moisture=m,
                humidity=h,
                crop=crop,
                rain=rain,
                target=target,
                forecast=round(prediction, 2),
                reason=(
                    "Manual " + control
                    if control != "Auto"
                    else (
                        "Rain hold"
                        if rain >= 3
                        else "Forecast below target" if pump else "Target met"
                    )
                ),
                litres=5 if pump else 0,
                schedule="Next 06:00 · 5 min" if pump else "Recheck tomorrow",
            )
        g = number("gas", 100)
        f = data["flame"]
        if type(f) != bool:
            raise ValueError()
        alarm = f or g >= 75 or t >= 70
        return dict(
            status="Alarm" if alarm else "Watch" if g >= 45 or t >= 50 else "Clear",
            temperature=t,
            gas=g,
            flame=f,
            buzzer=alarm,
            ventilation=control == "On" or control == "Auto" and g >= 45,
        )
    except (KeyError, TypeError, ValueError, OverflowError):
        return dict(status="Sensor fault")


@st.fragment(run_every=3 if live else None)
def monitor():
    if live:
        client, state = listener()
        stamp, data = state.get("sample", (0, {}))
        stale = not client.is_connected() or time.monotonic() - stamp > 15
        st.caption("Offline or stale" if stale else "Connected · recent message")
    else:
        stale = False
        data = (
            dict(temperature=temperature, moisture=moisture, humidity=humidity)
            if farm
            else dict(temperature=temperature, gas=gas, flame=flame)
        )
        st.caption("Connected to local simulator")
    result = evaluate(data, control, broken or stale)
    if result["status"] in ["Alarm", "Sensor fault", "Watch"]:
        st.error("Simulation alert · " + result["status"])
        if result.get("buzzer"):
            import numpy as np

            st.audio(
                0.08 * np.sin(np.arange(2400) * 2 * np.pi * 660 / 8000),
                sample_rate=8000,
                autoplay=True,
            )
    else:
        st.success(result["status"])
    cols = st.columns(3)
    for i, (k, v) in enumerate(result.items()):
        cols[i % 3].metric(k.title(), str(v))
    if farm:
        st.caption(
            "Auto schedules one 5 L cycle below the crop target when rain is under 3 mm. Hot, dry air raises the demo target by two."
        )
    result["alert"] = result["status"] in ("Watch", "Alarm", "Sensor fault")
    result["source"] = "MQTT" if live else "simulator"
    result["control"] = control
    if result["alert"]:
        st.toast("Simulated alert · " + result["status"])
    record = st.button("Record reading")
    if live and st.session_state.get("last") != (stamp, stale):
        st.session_state.last = (stamp, stale)
        record = True
    history(result if record else None)
    if farm:
        with closing(sqlite3.connect("events.sqlite3")) as db, db:
            volumes = [
                e["litres"]
                for d, in db.execute("select data from events")
                if "litres" in (e := json.loads(d))
            ]
            if volumes:
                st.metric("Avoided cycles", f"{volumes.count(0)} of {len(volumes)}")
                st.line_chart(
                    pd.DataFrame({"Cumulative simulated litres": volumes}).cumsum()
                )
            st.write(
                f"Simulation · {sum(volumes)} L used · {5*len(volumes)-sum(volumes)} L below a 5 L per reading baseline"
            )


monitor()
