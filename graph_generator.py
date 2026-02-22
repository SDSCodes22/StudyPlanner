import plotly.graph_objects as go
import plotly.io as pio
import os


def generate_dark_mode_radar_chart(data_dict, filename="subject_radar_plot.png"):
    if len(data_dict) == 0:
        return
    categories = list(data_dict.keys())
    values = list(data_dict.values())
    values = [*values, values[0]]
    categories = [*categories, categories[0]]

    # Dark mode color scheme using HEX format
    background_color = "#0f1c47"  # Dark Blue background
    radar_fill_color = "#35523d"  # Dark Green
    text_color = "white"  # White text
    plot_background_color = "#4f597a"
    radar_outline_color = "#3aad5c"  # Deep Green outline

    font_config = {"color": text_color, "family": "assets/ApercuMono.ttf"}
    fig = go.Figure(
        data=[
            go.Scatterpolar(
                r=values,
                theta=categories,
                fill="toself",
                fillcolor=radar_fill_color,
                line=dict(color=radar_outline_color),
                textfont=dict(color=text_color),
            )
        ],
        layout=go.Layout(
            title=go.layout.Title(text="Subject Strengths"),
            polar={
                "bgcolor": "#4f597a",
            },
            showlegend=False,
            paper_bgcolor=background_color,
            plot_bgcolor=plot_background_color,
            font=font_config,
        ),
    )
    fig.update_layout(
        font_family="Apercu Mono", title=dict(font=dict(size=48)), font_size=24
    )
    image_folder = (
        "/Users/munmun/Desktop/BabaisFolder/Coding/Python/Projects/StudyPlanner/assets"
    )
    if not os.path.exists(image_folder):
        os.makedirs(image_folder)

    image_path = os.path.join(image_folder, filename)

    pio.write_image(fig, image_path, width=1200, height=800)


if __name__ == "__main__":
    # Example data
    data_dict = {
        "Food Quality": 4,
        "Food Variety": 4,
        "Service Quality": 5,
        "Ambience": 4,
        "Affordability": 3,
    }
    generate_dark_mode_radar_chart(data_dict)
