
from flask import Blueprint, render_template, request
from backend.models.plant import Plant
import requests

plants_bp = Blueprint("plants", __name__, url_prefix="/plants")

GBIF_API = "https://api.gbif.org/v1"

HEADERS = {
    "User-Agent": "Greenary-Gardening-Website/1.0"
}


def gbif_get(endpoint, params=None):
    try:
        response = requests.get(
            f"{GBIF_API}/{endpoint}",
            params=params,
            headers=HEADERS,
            timeout=15
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("GBIF API Error:", error)
        return None


def get_first_text(records, field):
    if not isinstance(records, list):
        return None

    for record in records:
        value = record.get(field)

        if value and isinstance(value, str):
            if record.get("language") in (None, "eng", "en"):
                return value

    for record in records:
        value = record.get(field)
        if value and isinstance(value, str):
            return value

    return None


def get_gbif_plant_information(plant_name):

    data = {
        "scientific_name": None,
        "rank": None,
        "kingdom": None,
        "phylum": None,
        "class_name": None,
        "plant_order": None,
        "family": None,
        "genus": None,
        "status": None,
        "description": None,
        "image": None,
        "image_license": None,
        "image_creator": None,
        "common_names": [],
        "gbif_available": False
    }

    # Step 1: Match the plant name with GBIF taxonomy
    match = gbif_get(
        "species/match",
        {
            "name": plant_name,
            "kingdom": "Plantae"
        }
    )

    if not match or not match.get("usageKey"):
        # Try GBIF search if direct matching fails
        search_result = gbif_get(
            "species/search",
            {
                "q": plant_name,
                "rank": "SPECIES",
                "limit": 5
            }
        )

        results = search_result.get("results", []) if search_result else []

        if results:
            candidate = results[0]

            match = gbif_get(
                "species/match",
                {
                    "name": candidate.get("scientificName", ""),
                    "kingdom": "Plantae"
                }
            )

    if not match or not match.get("usageKey"):
        return data

    usage_key = match["usageKey"]

    # Step 2: Retrieve taxonomy
    taxon = gbif_get(f"species/{usage_key}")

    if taxon:
        data["scientific_name"] = taxon.get("scientificName")
        data["rank"] = taxon.get("rank")
        data["kingdom"] = taxon.get("kingdom")
        data["phylum"] = taxon.get("phylum")
        data["class_name"] = taxon.get("class")
        data["plant_order"] = taxon.get("order")
        data["family"] = taxon.get("family")
        data["genus"] = taxon.get("genus")
        data["status"] = taxon.get("taxonomicStatus")
        data["gbif_available"] = True

    # Step 3: Retrieve common names
    names = gbif_get(f"species/{usage_key}/vernacularNames")

    if isinstance(names, list):
        data["common_names"] = [
            item.get("vernacularName")
            for item in names[:10]
            if item.get("vernacularName")
        ]

    # Step 4: Retrieve descriptions
    descriptions = gbif_get(f"species/{usage_key}/descriptions")

    data["description"] = get_first_text(
        descriptions,
        "description"
    )

    # Step 5: Retrieve taxon media
    media_records = gbif_get(f"species/{usage_key}/media")

    if isinstance(media_records, list):
        for media in media_records:
            if media.get("identifier"):
                data["image"] = media.get("identifier")
                data["image_license"] = media.get("license")
                data["image_creator"] = media.get("creator")
                break

    # Step 6: If no taxon image, search occurrence photographs
    if not data["image"]:

        occurrences = gbif_get(
            "occurrence/search",
            {
                "taxon_key": usage_key,
                "media_type": "StillImage",
                "limit": 5
            }
        )

        if occurrences:
            for occurrence in occurrences.get("results", []):
                for media in occurrence.get("media", []):

                    if (
                        media.get("type") == "StillImage"
                        and media.get("identifier")
                    ):
                        data["image"] = media.get("identifier")
                        data["image_license"] = media.get("license")
                        data["image_creator"] = media.get("creator")
                        break

                if data["image"]:
                    break

    return data


@plants_bp.route("/")
def plants_page():

    search = request.args.get("search", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Plant.query

    if search:
        query = query.filter(
            Plant.name.ilike(f"%{search}%")
        )

    plants = query.order_by(
        Plant.name.asc()
    ).paginate(
        page=page,
        per_page=24,
        error_out=False
    )

    return render_template(
        "plants.html",
        plants=plants,
        search=search
    )


@plants_bp.route("/<int:plant_id>")
def plant_details_page(plant_id):

    plant = Plant.query.get_or_404(plant_id)

    gbif_info = get_gbif_plant_information(plant.name)

    return render_template(
        "plant_details.html",
        plant=plant,
        gbif=gbif_info
    )


@plants_bp.route("/care")
def plant_care_page():
    return render_template("plant_care.html")


@plants_bp.route("/tips")
def gardening_tips_page():
    return render_template("gardening_tips.html")
