import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import engine
import os


class PyroxenePrismGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Pyroxene Prism Explorer v1.0")
        self.root.geometry("750x650")

        self.measured_file = tk.StringVar()
        self.database_file = tk.StringVar()
        self.pressure = tk.StringVar(value="5.0")
        self.temp_min = tk.StringVar()
        self.temp_max = tk.StringVar()

        self.field_results = None
        self.volume_results = None

        self.build_gui()

    def log(self, msg):
        self.status_box.insert(tk.END, msg + "\n")
        self.status_box.see(tk.END)
        self.root.update()

    def build_gui(self):

        tk.Label(self.root, text="Measured Data File").pack(pady=5)
        tk.Entry(self.root, textvariable=self.measured_file, width=70).pack()
        tk.Button(self.root, text="Browse", command=self.select_measured_file).pack(pady=5)

        tk.Label(self.root, text="Thermocalc Database File").pack(pady=5)
        tk.Entry(self.root, textvariable=self.database_file, width=70).pack()
        tk.Button(self.root, text="Browse", command=self.select_database_file).pack(pady=5)

        tk.Label(self.root, text="Pressure (kbar)").pack(pady=5)

        pressure_options = ["1.0", "2.0", "5.0", "10.0"]
        tk.OptionMenu(self.root, self.pressure, *pressure_options).pack()

        tk.Label(self.root, text="Minimum Temperature (optional)").pack(pady=5)
        tk.Entry(self.root, textvariable=self.temp_min).pack()

        tk.Label(self.root, text="Maximum Temperature (optional)").pack(pady=5)
        tk.Entry(self.root, textvariable=self.temp_max).pack()

        tk.Button(
            self.root,
            text="Run Analysis",
            command=self.run_analysis,
            bg="lightgreen",
            height=2,
            width=25
        ).pack(pady=10)

        tk.Button(
            self.root,
            text="Export Field Results",
            command=self.export_field_results,
            bg="lightblue",
            width=25
        ).pack(pady=5)

        tk.Button(
            self.root,
            text="Export Volume Results",
            command=self.export_volume_results,
            bg="lightblue",
            width=25
        ).pack(pady=5)

        tk.Button(
            self.root,
            text="Export Plot HTML",
            command=self.export_plot_html,
            bg="lightblue",
            width=25
        ).pack(pady=5)

        tk.Label(self.root, text="Status Log").pack(pady=10)

        self.status_box = tk.Text(self.root, height=15, width=90)
        self.status_box.pack()

    def select_measured_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv")]
        )
        if filename:
            self.measured_file.set(filename)

    def select_database_file(self):
        filename = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv")]
        )
        if filename:
            self.database_file.set(filename)

    def run_analysis(self):
        try:
            self.log("Loading files...")

            engine.MEASURED_DATA_FILE = self.measured_file.get()
            engine.DATABASE_FILE = self.database_file.get()
            engine.SELECTED_PRESSURE = float(self.pressure.get())

            engine.TEMP_MIN = float(self.temp_min.get()) if self.temp_min.get() else None
            engine.TEMP_MAX = float(self.temp_max.get()) if self.temp_max.get() else None

            measured_df = engine.load_dataset(engine.MEASURED_DATA_FILE)
            measured_df, invalid = engine.validate_dataset(measured_df)
            measured_df = engine.process_dataset(measured_df)

            self.log("Measured data processed.")

            equilibrium_df = engine.load_thermocalc_database(engine.DATABASE_FILE)
            equilibrium_df = engine.filter_pressure(equilibrium_df, engine.SELECTED_PRESSURE)
            equilibrium_df = engine.filter_temperature(equilibrium_df)
            equilibrium_df = engine.filter_datasets(equilibrium_df)
            equilibrium_df = engine.map_equilibrium_coordinates(equilibrium_df)

            self.log("Equilibrium database processed.")

            self.field_results = engine.identify_equilibrium_fields(
                measured_df,
                equilibrium_df
            )

            self.log("Equilibrium field identification complete.")

            self.volume_results = engine.identify_volume_membership(measured_df)

            self.log("Volume membership identification complete.")

            engine.plot_prism(measured_df, equilibrium_df)

            self.log("Plot generated successfully.")

            messagebox.showinfo(
                "Success",
                "Analysis completed successfully."
            )

        except Exception as e:
            self.log("ERROR: " + str(e))
            messagebox.showerror("Error", str(e))

    def export_field_results(self):
        if self.field_results is None:
            messagebox.showwarning("Warning", "Run analysis first.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx"
        )

        if filename:
            self.field_results.to_excel(filename, index=False)
            self.log(f"Field results exported to {filename}")

    def export_volume_results(self):
        if self.volume_results is None:
            messagebox.showwarning("Warning", "Run analysis first.")
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx"
        )

        if filename:
            self.volume_results.to_excel(filename, index=False)
            self.log(f"Volume results exported to {filename}")

    def export_plot_html(self):
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".html"
            )

            if filename:
                self.log("Rebuilding plot for export...")

                measured_df = engine.load_dataset(engine.MEASURED_DATA_FILE)
                measured_df, _ = engine.validate_dataset(measured_df)
                measured_df = engine.process_dataset(measured_df)

                equilibrium_df = engine.load_thermocalc_database(engine.DATABASE_FILE)
                equilibrium_df = engine.filter_pressure(equilibrium_df, engine.SELECTED_PRESSURE)
                equilibrium_df = engine.filter_temperature(equilibrium_df)
                equilibrium_df = engine.filter_datasets(equilibrium_df)
                equilibrium_df = engine.map_equilibrium_coordinates(equilibrium_df)

                fig = engine.go.Figure()
                engine.add_prism(fig)
                engine.add_measured_points(fig, measured_df)
                engine.add_equilibrium_boundaries(fig, equilibrium_df)
                engine.add_equilibrium_paths(fig, equilibrium_df)

                if engine.SHOW_EQUILIBRIUM_VOLUMES:
                    engine.add_equilibrium_volumes(fig, equilibrium_df)

                fig.write_html(filename)

                self.log(f"Plot exported to {filename}")

        except Exception as e:
            self.log("ERROR: " + str(e))
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = PyroxenePrismGUI(root)
    root.mainloop()
