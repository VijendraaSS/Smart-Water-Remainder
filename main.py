import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

DATA_FILE = "hydration_dataset.csv"
LOG_FILE = "water_log.csv"

# ---------------- LOAD DATA ---------------- #
df = pd.read_csv(DATA_FILE)
df["Daily_Water_Litres"] = pd.to_numeric(df["Daily_Water_Litres"], errors="coerce")
df = df.dropna(subset=["Daily_Water_Litres"])
def categorize_water(x):
    if x < 2.5:
        return "Low"
    elif x < 3.5:
        return "Medium"
    else:
        return "High"

df["Hydration_Level"] = df["Daily_Water_Litres"].apply(categorize_water)
df["Activity_Level"] = df["Activity_Level"].map({"Low":1,"Medium":2,"High":3})

X = df[["Age","Weight_kg","Activity_Level","Temperature_C"]]
y = df["Hydration_Level"]

X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.4,random_state=42)

# ---------------- MODEL TRAINING ---------------- #
models = {
    "Decision Tree": DecisionTreeClassifier(),
    "Random Forest": RandomForestClassifier(),
    "KNN": KNeighborsClassifier(n_neighbors=3),
    "Naive Bayes": GaussianNB()
}

results = []
trained_models = {}

for name, model in models.items():
    model.fit(X_train,y_train)
    preds = model.predict(X_test)

    acc = accuracy_score(y_test,preds)
    prec = precision_score(y_test,preds,average='macro')
    rec = recall_score(y_test,preds,average='macro')
    f1 = f1_score(y_test,preds,average='macro')

    results.append([name,acc,prec,rec,f1])
    trained_models[name] = model

metrics_df = pd.DataFrame(results,
                          columns=["Algorithm","Accuracy",
                                   "Precision","Recall","F1"])

best_model_name = metrics_df.sort_values("Accuracy",ascending=False)["Algorithm"].iloc[0]
best_model = trained_models[best_model_name]

# ---------------- GUI ---------------- #
root = tk.Tk()
root.title("💧 AI Smart Hydration System")
root.geometry("720x880")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")

main = ttk.Frame(root,padding=20)
main.pack(fill="both",expand=True)

ttk.Label(main,text="AI Smart Hydration System",
          font=("Helvetica",16,"bold")).pack(pady=10)

# -------- INPUTS -------- #
def create_input(label):
    frame = ttk.Frame(main)
    frame.pack(fill="x",pady=5)
    ttk.Label(frame,text=label,width=20).pack(side="left")
    entry = ttk.Entry(frame)
    entry.pack(side="right",fill="x",expand=True)
    return entry

age_entry = create_input("Age")
weight_entry = create_input("Weight (kg)")
temp_entry = create_input("Temperature (°C)")

activity_frame = ttk.Frame(main)
activity_frame.pack(fill="x",pady=5)
ttk.Label(activity_frame,text="Activity Level",width=20).pack(side="left")
activity_var = tk.StringVar(value="Low")
ttk.Combobox(activity_frame,textvariable=activity_var,
             values=["Low","Medium","High"],
             state="readonly").pack(side="right",fill="x",expand=True)

# -------- GLOBALS -------- #
predicted_litres = 2.5
interval_seconds = 0
countdown_job = None
remaining_time = 0

# -------- PREDICTION -------- #
def predict():
    global predicted_litres, interval_seconds
    try:
        age = int(age_entry.get())
        weight = float(weight_entry.get())
        temp = float(temp_entry.get())
        activity = {"Low":1,"Medium":2,"High":3}[activity_var.get()]

        input_data = pd.DataFrame([[age,weight,activity,temp]],
                                  columns=["Age","Weight_kg","Activity_Level","Temperature_C"])

        level = best_model.predict(input_data)[0]

        water = weight * 0.033
        if activity == 2: water += 0.5
        elif activity == 3: water += 1
        if temp > 35: water += 1
        elif temp > 30: water += 0.5

        predicted_litres = round(water,2)
        interval_seconds = int((16*60*60)/(predicted_litres*4))

        result_label.config(
            text=f"Predicted Level: {level}\n"
                 f"Recommended: {predicted_litres} L/day\n"
                 f"Reminder Interval: {interval_seconds//60} min\n"
                 f"Best Model: {best_model_name}"
        )
    except:
        messagebox.showerror("Error","Invalid Input")

# -------- COUNTDOWN -------- #
def update_countdown():
    global remaining_time,countdown_job
    if remaining_time>0:
        mins = remaining_time//60
        secs = remaining_time%60
        timer_label.config(text=f"Next Reminder In: {mins:02d}:{secs:02d}")
        remaining_time-=1
        countdown_job = root.after(1000,update_countdown)
    else:
        messagebox.showinfo("💧 Reminder","Time to drink water!")
        start_reminder()

def start_reminder():
    global remaining_time
    if interval_seconds==0:
        messagebox.showwarning("Warning","Predict first!")
        return
    remaining_time = interval_seconds
    update_countdown()

def stop_reminder():
    global countdown_job
    if countdown_job:
        root.after_cancel(countdown_job)
        timer_label.config(text="Reminder Stopped ❌")

# -------- LOGGING -------- #
def log_water():
    now = datetime.now()
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE,"a") as f:
        if not file_exists:
            f.write("datetime,amount_ml\n")
        f.write(f"{now},250\n")
    load_logs()

def load_logs():
    for row in tree.get_children():
        tree.delete(row)
    if os.path.exists(LOG_FILE):
        df_log = pd.read_csv(LOG_FILE)
        total = df_log["amount_ml"].sum()
        for _,row in df_log.iterrows():
            tree.insert("", "end", values=(row["datetime"],row["amount_ml"]))
        total_label.config(text=f"Total Intake: {total} ml")

# -------- CHARTS -------- #
def show_bar_chart():
    if os.path.exists(LOG_FILE):
        df_log = pd.read_csv(LOG_FILE)
        df_log["datetime"]=pd.to_datetime(df_log["datetime"])
        df_log["date"]=df_log["datetime"].dt.date
        daily_totals=df_log.groupby("date")["amount_ml"].sum()
        plt.figure()
        daily_totals.plot(kind="bar")
        plt.title("Daily Water Intake")
        plt.ylabel("ml")
        plt.show()

def show_scatter_plot():
    plt.figure()
    plt.scatter(df["Weight_kg"],df["Daily_Water_Litres"])
    plt.xlabel("Weight (kg)")
    plt.ylabel("Water (Litres)")
    plt.title("Weight vs Water Requirement")
    plt.show()

# -------- METRICS TABLE (PERCENTAGE) -------- #
def show_metrics_table():
    metrics_window = tk.Toplevel(root)
    metrics_window.title("Model Evaluation Metrics")
    metrics_window.geometry("800x350")

    columns = ("Algorithm","Accuracy (%)","Precision (%)","Recall (%)","F1 Score (%)")
    tree_metrics = ttk.Treeview(metrics_window,columns=columns,show="headings")

    for col in columns:
        tree_metrics.heading(col,text=col)
        tree_metrics.column(col,width=150,anchor="center")

    tree_metrics.pack(fill="both",expand=True)

    for _,row in metrics_df.iterrows():
        tree_metrics.insert("","end",values=(
            row["Algorithm"],
            f"{row['Accuracy']*100:.2f}%",
            f"{row['Precision']*100:.2f}%",
            f"{row['Recall']*100:.2f}%",
            f"{row['F1']*100:.2f}%"
        ))

# -------- RESET -------- #
def reset_system():
    global countdown_job,interval_seconds,remaining_time
    if countdown_job:
        root.after_cancel(countdown_job)
    interval_seconds=0
    remaining_time=0
    age_entry.delete(0,tk.END)
    weight_entry.delete(0,tk.END)
    temp_entry.delete(0,tk.END)
    activity_var.set("Low")
    result_label.config(text="")
    timer_label.config(text="System Reset 🔄")

# -------- BUTTONS -------- #
ttk.Button(main,text="Predict Hydration",command=predict).pack(pady=10)
ttk.Button(main,text="Start Reminder",command=start_reminder).pack()
ttk.Button(main,text="Stop Reminder",command=stop_reminder).pack(pady=5)
ttk.Button(main,text="Log 250ml",command=log_water).pack(pady=5)
ttk.Button(main,text="Show Bar Chart",command=show_bar_chart).pack(pady=5)
ttk.Button(main,text="Show Scatter Plot",command=show_scatter_plot).pack(pady=5)
ttk.Button(main,text="Show Model Metrics",command=show_metrics_table).pack(pady=5)
ttk.Button(main,text="Reset System",command=reset_system).pack(pady=10)

result_label = ttk.Label(main,text="")
result_label.pack(pady=10)

timer_label = ttk.Label(main,text="Timer Not Started",
                        font=("Helvetica",12,"bold"))
timer_label.pack(pady=10)

columns=("DateTime","Amount (ml)")
tree=ttk.Treeview(main,columns=columns,show="headings",height=8)
for col in columns:
    tree.heading(col,text=col)
    tree.column(col,width=320)
tree.pack(pady=10)

total_label = ttk.Label(main,text="Total Intake: 0 ml",
                        font=("Helvetica",11,"bold"))
total_label.pack()

load_logs()
root.mainloop()