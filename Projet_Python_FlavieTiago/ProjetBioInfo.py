# -*- coding: utf-8 -*-
"""
Created on Fri Nov 27 11:28:06 2026

@author: kitsu
"""
# Libraries
import matplotlib.pyplot as plt
import math
from random import randint
import os

# File and folder names
entered_name = "data_real.csv"
entered_folder = "input/"
entered_path = entered_folder + entered_name
graphics_folder = "images/"
output_folder = "output/"

# Reading the CSV file
def read_file(filepath):
    data = []
    # Open data + read first line
    f = open(filepath, "r")
    line = f.readline()
    while line != "":
        # Process + get next line (1)
        line = line.replace("\n", "")
        line_data = line.split(";")
        # Adding to the main list
        data.append(line_data)
        # Get next line (2)
        line = f.readline()
    # close the file
    f.close()
    return data

# Writing the CSV file
def write_file(filepath, data):
    f = open(filepath, "w")
    # Join the values + Write the line + move to the next one
    for line in data:
        text = ";".join(line)
        f.write(text + "\n")

    f.close()

# Selection of data according to the organ
def filter_organ(data, organ):
    data_site = []
    # Preserve column names
    data_site.append(data[0])
    # Check the organ of each observation
    for i in range(1, len(data)):
        line = data[i]
        if line[8] == organ:
            data_site.append(line)
            
    # Save the selected observations in a new CSV file
    output_path = output_folder + organ + ".csv"
    write_file(output_path, data_site)

    return data_site

# Selection of data according to the treatment
def filter_treatment(data, treatment):
    data_treatment = []
    data_treatment.append(data[0])
    # Keep observations matching the selected treatment
    for i in range(1, len(data)):
        line = data[i]
        if line[2] == treatment:
            data_treatment.append(line)

    return data_treatment

# Recovery of experimental days
def get_days(data):
    days = []
    for i in range(1, len(data)):
        # Convert the experimental day into an integer
        day = int(data[i][5])
        # Avoid storing the same day several times
        if day not in days:
            days.append(day)
            
    # Sort the days in chronological order
    days.sort()

    return days

# Calculating Values for the graph
def calculate_values(data, days):
    x_values = []
    y_min = []
    y_max = []
    y_avg = []

    for day in days:
        values = []
        # Collect bacterial counts for the selected day
        for i in range(1, len(data)):
            line = data[i]
            if int(line[5]) == day:
                bacteria = float(line[9])
                # Keep positive values for logarithmic conversion
                if bacteria > 0:
                    values.append(bacteria)

        # calculation of statistics (only if the values exist)
        if len(values) > 0:
            x_values.append(day)
            minimum = min(values)
            maximum = max(values)
            average = sum(values) / len(values)

            # Convert the results into base-10 logarithms
            y_min.append(math.log10(minimum))
            y_max.append(math.log10(maximum))
            y_avg.append(math.log10(average))

    return x_values, y_min, y_max, y_avg

# Creation of faecal bacteria graph
def graph_fecal(data):
    # Separate the two treatment groups
    antibiotic = filter_treatment(data, "Antibiotic")
    placebo = filter_treatment(data, "Placebo")
    days = get_days(data)
    
    # Calculate statistics for both groups
    x_a, min_a, max_a, avg_a = calculate_values(antibiotic, days)
    x_p, min_p, max_p, avg_p = calculate_values(placebo, days)
    
    # Create the figure
    figure, graph = plt.subplots()

    # Antibiotic group (minimum, maximum and average)
    graph.plot(x_a, min_a, color="red", alpha=0.4)
    graph.plot(x_a, max_a, color="red", alpha=0.4)
    graph.plot(x_a, avg_a, color="red", linestyle="--", label="Antibiotic")
    # Fill the area between the minimum and maximum
    graph.fill_between(x_a, min_a, max_a, color="red", alpha=0.2)

    # Placebo group (minimum, maximum and average)
    graph.plot(x_p, min_p, color="blue", alpha=0.4)
    graph.plot(x_p, max_p, color="blue", alpha=0.4)
    graph.plot(x_p, avg_p, color="blue", linestyle="--", label="Placebo")
    graph.fill_between(x_p, min_p, max_p, color="blue", alpha=0.2)
    
    # Add the graph title and axis labels
    graph.set_title("Fecal live bacteria")
    graph.set_xlabel("Experimental day")
    graph.set_ylabel("log10(live bacteria/wet g)")
    # Display the grid and legend
    graph.grid(True)
    graph.legend()
    
    # Adjust the layout and save the figure
    plt.tight_layout()
    figure.savefig(graphics_folder + "fecal_real.png")

    plt.show()

# Retrieving values for boxplots
def get_bacteria(data):
    values = []
    for i in range(1, len(data)):
        bacteria = float(data[i][9])
        # Store the logarithm of each positive measurement
        if bacteria > 0:
            values.append(math.log10(bacteria))

    return values

# Cecum and Ileum graphs
def graph_boxplot(data, organ):
    # Separate the treatments and collect bacterial counts
    antibiotic = filter_treatment(data, "Antibiotic")
    placebo = filter_treatment(data, "Placebo")
    y_antibiotic = get_bacteria(antibiotic)
    y_placebo = get_bacteria(placebo)

    figure, graph = plt.subplots()

    # Creation of the boxes
    boxes = graph.boxplot([y_placebo, y_antibiotic], patch_artist=True, 
                          showfliers=False)
    # Set the box colors
    colors = ["blue", "red"]

    for i in range(2):
        boxes["boxes"][i].set_facecolor(colors[i])
        boxes["boxes"][i].set_alpha(0.25)

    # Create lists for the horizontal positions of the points
    x_placebo = []
    x_antibiotic = []
    # Randomly spread the points to avoid overlapping
    for value in y_placebo:
        x_placebo.append(randint(90, 110) / 100)

    for value in y_antibiotic:
        x_antibiotic.append(randint(190, 210) / 100)
        
    # Display individual Placebo measurements
    graph.plot(x_placebo, y_placebo,
               linestyle="None", marker="o",
               color="blue", alpha=0.3,
               label="Placebo")
    
    # Display individual Antibiotic measurements
    graph.plot(x_antibiotic, y_antibiotic,
               linestyle="None", marker="o",
               color="red", alpha=0.3,
               label="Antibiotic")

    # Add the title and axis labels
    graph.set_title(organ + " live bacteria")
    graph.set_xlabel("Treatment")
    graph.set_ylabel("log10(live bacteria/wet g)")

    # Replace the numerical positions with treatment names
    graph.set_xticks([1, 2])
    graph.set_xticklabels(["Placebo", "Antibiotic"])

    graph.grid(True)
    graph.legend()

    # Adjust the layout and save the figure
    plt.tight_layout()
    figure.savefig(graphics_folder + organ + "_real.png")

    plt.show()

#==============================================================================
# Main program

# Create the output folders if they don't exist
os.makedirs(graphics_folder, exist_ok=True)
os.makedirs(output_folder, exist_ok=True)

# Read the experimental data
input_data = read_file(entered_path)

# Separate and save the data for each sampling site
data_colon = filter_organ(input_data, "Colon")
data_caecum = filter_organ(input_data, "Caecum")
data_ileum = filter_organ(input_data, "Ileum")

# Generate the three required graphs
graph_fecal(data_colon)
graph_boxplot(data_caecum, "Caecum")
graph_boxplot(data_ileum, "Ileum")