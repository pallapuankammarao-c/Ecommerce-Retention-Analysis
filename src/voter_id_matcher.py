"""
Voter List & ID Card Recognition Engine
Extracts face/photo, name, address from ID card images and matches against Voter List (Electoral Roll).
"""

import os
import re
import json
import difflib
from pathlib import Path
import pandas as pd
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cv2

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
SAMPLES_DIR = BASE_DIR / "dashboard" / "sample_cards"

# ------------------------------------------------------------------------------
# 1. VOTER LIST DATABASE INITIALIZER
# ------------------------------------------------------------------------------
DEFAULT_VOTERS = [
    {
        "epic_no": "WBF1289345",
        "name": "Rajesh Kumar Sharma",
        "relative_name": "Ramesh Chandra Sharma",
        "relation_type": "Father",
        "gender": "Male",
        "age": 38,
        "address": "Flat 402, Shanti Vihar, MG Road, Sector 14, Gurugram, Haryana - 122001",
        "constituency_no": 76,
        "constituency_name": "Badshahpur",
        "part_no": 142,
        "serial_no": 489,
        "polling_station": "Govt Sr Secondary School, Room No. 3, Sector 14",
        "status": "Active / Verified Voter",
        "state": "Haryana",
        "district": "Gurugram"
    },
    {
        "epic_no": "DLX9842103",
        "name": "Priya Patel",
        "relative_name": "Suresh Bhai Patel",
        "relation_type": "Father",
        "gender": "Female",
        "age": 29,
        "address": "House No. 12B, Green Park Extension, New Delhi - 110016",
        "constituency_no": 42,
        "constituency_name": "Kasturba Nagar",
        "part_no": 88,
        "serial_no": 215,
        "polling_station": "Kendriya Vidyalaya, Main Auditorium, Andrews Ganj",
        "status": "Active / Verified Voter",
        "state": "Delhi",
        "district": "South Delhi"
    },
    {
        "epic_no": "MHR4501928",
        "name": "Anil Deshmukh",
        "relative_name": "Vasant Rao Deshmukh",
        "relation_type": "Father",
        "gender": "Male",
        "age": 45,
        "address": "Bungalow 7, Shivaji Park Road No 3, Dadar West, Mumbai - 400028",
        "constituency_no": 181,
        "constituency_name": "Mahim",
        "part_no": 104,
        "serial_no": 67,
        "polling_station": "Balmohan Vidyamandir Primary Wing, Dadar",
        "status": "Active / Verified Voter",
        "state": "Maharashtra",
        "district": "Mumbai City"
    },
    {
        "epic_no": "KAR7362910",
        "name": "Ananya Hegde",
        "relative_name": "Karthik Hegde",
        "relation_type": "Husband",
        "gender": "Female",
        "age": 34,
        "address": "#284, 12th Main Road, 4th Block, Koramangala, Bengaluru - 560034",
        "constituency_no": 173,
        "constituency_name": "BTM Layout",
        "part_no": 65,
        "serial_no": 312,
        "polling_station": "St. Francis High School, Room 102, Koramangala",
        "status": "Active / Verified Voter",
        "state": "Karnataka",
        "district": "Bengaluru Urban"
    },
    {
        "epic_no": "APV6192847",
        "name": "Venkata Ramanujam",
        "relative_name": "Subramanyam Raju",
        "relation_type": "Father",
        "gender": "Male",
        "age": 52,
        "address": "D.No 4-120/1, Arundelpet 6th Line, Guntur, Andhra Pradesh - 522002",
        "constituency_no": 94,
        "constituency_name": "Guntur West",
        "part_no": 115,
        "serial_no": 782,
        "polling_station": "Hindu College High School, East Wing, Guntur",
        "status": "Active / Verified Voter",
        "state": "Andhra Pradesh",
        "district": "Guntur"
    },
    {
        "epic_no": "TLG8271039",
        "name": "Lakshmi Narayana Reddy",
        "relative_name": "Nagi Reddy",
        "relation_type": "Father",
        "gender": "Male",
        "age": 41,
        "address": "Plot 88, Jubilee Hills Phase 3, Road No 45, Hyderabad - 500033",
        "constituency_no": 61,
        "constituency_name": "Jubilee Hills",
        "part_no": 72,
        "serial_no": 105,
        "polling_station": "Bharatiya Vidya Bhavan Public School, Film Nagar",
        "status": "Active / Verified Voter",
        "state": "Telangana",
        "district": "Hyderabad"
    },
    {
        "epic_no": "TND3920184",
        "name": "Kavitha Sundaram",
        "relative_name": "K. Sundaramurthy",
        "relation_type": "Father",
        "gender": "Female",
        "age": 27,
        "address": "New No. 18, 3rd Cross Street, Gandhi Nagar, Adyar, Chennai - 600020",
        "constituency_no": 26,
        "constituency_name": "Velachery",
        "part_no": 91,
        "serial_no": 420,
        "polling_station": "Adyar Corporation Middle School, Hall 2",
        "status": "Active / Verified Voter",
        "state": "Tamil Nadu",
        "district": "Chennai"
    },
    {
        "epic_no": "UPB5029183",
        "name": "Mohammad Rizwan Khan",
        "relative_name": "Abdul Hameed Khan",
        "relation_type": "Father",
        "gender": "Male",
        "age": 36,
        "address": "House 14/82, Civil Lines, Near Subhash Chowk, Prayagraj, UP - 211001",
        "constituency_no": 262,
        "constituency_name": "Allahabad City North",
        "part_no": 134,
        "serial_no": 591,
        "polling_station": "Boys' High School & College, Senior Hall, Civil Lines",
        "status": "Active / Verified Voter",
        "state": "Uttar Pradesh",
        "district": "Prayagraj"
    }
]

def init_voter_database():
    """Ensure voter database CSV and JSON exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = DATA_DIR / "voter_list_database.csv"
    json_path = DATA_DIR / "voter_list_database.json"
    
    df = pd.DataFrame(DEFAULT_VOTERS)
    df.to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_VOTERS, f, indent=2)
    return df

# ------------------------------------------------------------------------------
# 2. FACE / PIC EXTRACTION
# ------------------------------------------------------------------------------
def extract_photo_from_image(image_input):
    """
    Detects and crops the person's face/photo from the card image.
    Supports PIL Image or filepath.
    Returns: (PIL.Image of cropped photo, bounding_box_dict)
    """
    if isinstance(image_input, (str, Path)):
        img_bgr = cv2.imread(str(image_input))
        pil_img = Image.open(image_input).convert("RGB")
    elif isinstance(image_input, Image.Image):
        pil_img = image_input.convert("RGB")
        img_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    else:
        # Array
        pil_img = Image.fromarray(image_input).convert("RGB")
        img_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    
    # Try Haar Cascade face detector
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(40, 40))
    
    h_img, w_img = img_bgr.shape[:2]
    
    if len(faces) > 0:
        # Pick largest face
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        x, y, w, h = faces[0]
        # Expand slightly for passport-style crop
        pad_x = int(w * 0.25)
        pad_y = int(h * 0.35)
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(w_img, x + w + pad_x)
        y2 = min(h_img, y + h + int(pad_y * 1.2))
        
        cropped_pil = pil_img.crop((x1, y1, x2, y2))
        return cropped_pil, {"x": int(x1), "y": int(y1), "w": int(x2 - x1), "h": int(y2 - y1), "method": "haar_face"}
    
    # Fallback: ID card photo is conventionally on the right or left top quadrant
    # Crop candidate ID portrait region (e.g. Right side 25% width, 40% height)
    crop_x1 = int(w_img * 0.65)
    crop_y1 = int(h_img * 0.18)
    crop_x2 = int(w_img * 0.95)
    crop_y2 = int(h_img * 0.65)
    cropped_pil = pil_img.crop((crop_x1, crop_y1, crop_x2, crop_y2))
    return cropped_pil, {"x": crop_x1, "y": crop_y1, "w": crop_x2 - crop_x1, "h": crop_y2 - crop_y1, "method": "layout_portrait_crop"}

# ------------------------------------------------------------------------------
# 3. TEXT & DETAIL PARSER
# ------------------------------------------------------------------------------
def parse_id_details_from_text(raw_text):
    """
    Parses person name, address, relative name, and EPIC ID from extracted OCR text.
    """
    text_clean = raw_text.replace("\r", " ").strip()
    lines = [line.strip() for line in raw_text.split("\n") if line.strip()]
    
    parsed = {
        "epic_no": "",
        "name": "",
        "relative_name": "",
        "address": "",
        "gender": "",
        "age": ""
    }
    
    # 1. EPIC ID match (3 letters followed by 7 digits or similar pattern)
    epic_match = re.search(r'\b([A-Z]{3}\s?[0-9]{7})\b', text_clean)
    if epic_match:
        parsed["epic_no"] = epic_match.group(1).replace(" ", "")
        
    # 2. Name extraction
    name_patterns = [
        r'(?:Elector\'?s?\s+Name|Voter\'?s?\s+Name|Name|Full\s+Name)\s*[:\-]?\s*([A-Za-z\s\.\'\-]{3,40})',
        r'(?:नाम|Name)\s*[:\-]?\s*([A-Za-z\s\.\'\-]{3,40})'
    ]
    for pattern in name_patterns:
        match = re.search(pattern, text_clean, re.IGNORECASE)
        if match:
            cand = match.group(1).strip()
            # Clean trailing labels
            cand = re.split(r'(?:Father|Husband|Mother|Relative|Address|DOB|Date|Age|Gender)', cand, flags=re.IGNORECASE)[0].strip()
            if len(cand) > 2:
                parsed["name"] = cand
                break
                
    # 3. Relative Name
    rel_patterns = [
        r'(?:Father\'?s?\s+Name|Husband\'?s?\s+Name|Relative\'?s?\s+Name)\s*[:\-]?\s*([A-Za-z\s\.\'\-]{3,40})'
    ]
    for pattern in rel_patterns:
        match = re.search(pattern, text_clean, re.IGNORECASE)
        if match:
            cand = match.group(1).strip()
            cand = re.split(r'(?:Address|DOB|Date|Age|Gender|House)', cand, flags=re.IGNORECASE)[0].strip()
            if len(cand) > 2:
                parsed["relative_name"] = cand
                break
                
    # 4. Address extraction
    addr_patterns = [
        r'(?:Address|Res(?:idence)?|Add)\s*[:\-]?\s*([A-Za-z0-9\s\,\.\-\/\#]{10,120})'
    ]
    for pattern in addr_patterns:
        match = re.search(pattern, text_clean, re.IGNORECASE)
        if match:
            parsed["address"] = match.group(1).strip()
            break
            
    # Fallback name search from raw lines if not found
    if not parsed["name"]:
        for line in lines:
            line_str = line.strip()
            if not re.search(r'(election|commission|identity|card|voter|india|govt|elector)', line_str, re.IGNORECASE):
                words = line_str.split()
                if 2 <= len(words) <= 4 and all(w.isalpha() for w in words):
                    parsed["name"] = line_str
                    break

    return parsed

# ------------------------------------------------------------------------------
# 4. VOTER LIST SEARCH & MATCHING ENGINE
# ------------------------------------------------------------------------------
def search_voter_list(query_name=None, query_epic=None, query_address=None, voters_df=None):
    """
    Searches the Voter List dataset for matches.
    Uses multi-field weighted fuzzy similarity scoring.
    """
    if voters_df is None:
        csv_path = DATA_DIR / "voter_list_database.csv"
        if not csv_path.exists():
            voters_df = init_voter_database()
        else:
            voters_df = pd.read_csv(csv_path)
            
    results = []
    
    clean_qname = query_name.strip().lower() if query_name else ""
    clean_qepic = query_epic.strip().upper().replace(" ", "") if query_epic else ""
    clean_qaddr = query_address.strip().lower() if query_address else ""
    
    for idx, row in voters_df.iterrows():
        voter_name = str(row.get("name", "")).strip().lower()
        voter_epic = str(row.get("epic_no", "")).strip().upper().replace(" ", "")
        voter_addr = str(row.get("address", "")).strip().lower()
        
        score = 0.0
        match_reasons = []
        
        # 1. Exact EPIC match
        if clean_qepic and clean_qepic == voter_epic:
            score = 100.0
            match_reasons.append("Exact EPIC / Voter ID match")
            
        else:
            # 2. Name similarity
            if clean_qname:
                # String similarity
                name_sim = difflib.SequenceMatcher(None, clean_qname, voter_name).ratio()
                
                # Check token containment (e.g. "Rajesh Sharma" in "Rajesh Kumar Sharma")
                q_tokens = set(clean_qname.split())
                v_tokens = set(voter_name.split())
                token_overlap = len(q_tokens.intersection(v_tokens)) / max(len(q_tokens), 1)
                
                name_score = max(name_sim, token_overlap) * 75.0
                if name_score >= 40.0:
                    score += name_score
                    match_reasons.append(f"Name Match ({int(name_score * 1.33)}% similarity)")
                    
            # 3. Address similarity
            if clean_qaddr and score > 0:
                addr_sim = difflib.SequenceMatcher(None, clean_qaddr, voter_addr).ratio()
                q_addr_tokens = set(re.findall(r'\w+', clean_qaddr))
                v_addr_tokens = set(re.findall(r'\w+', voter_addr))
                common_words = q_addr_tokens.intersection(v_addr_tokens)
                if len(common_words) >= 2:
                    addr_bonus = min(25.0, len(common_words) * 6.0)
                    score += addr_bonus
                    match_reasons.append(f"Address tokens matched: {', '.join(list(common_words)[:3])}")
                    
        if score >= 35.0 or (clean_qepic and clean_qepic == voter_epic):
            entry = dict(row)
            entry["match_score"] = round(min(score, 100.0), 1)
            entry["match_reasons"] = match_reasons
            results.append(entry)
            
    # Sort by match score descending
    results = sorted(results, key=lambda x: x["match_score"], reverse=True)
    return results

# ------------------------------------------------------------------------------
# 5. SAMPLE ID CARD GENERATOR
# ------------------------------------------------------------------------------
def generate_sample_id_cards():
    """
    Creates high-quality realistic sample ID card images in dashboard/sample_cards/
    with person photos, names, and addresses so the user can test the system immediately.
    """
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    
    samples = [
        {
            "filename": "sample_voter_card_rajesh.png",
            "epic_no": "WBF1289345",
            "name": "Rajesh Kumar Sharma",
            "relative": "Ramesh Chandra Sharma",
            "gender": "Male",
            "age": "38",
            "address": "Flat 402, Shanti Vihar, MG Road, Sector 14, Gurugram, Haryana - 122001",
            "avatar_color": "#1e40af",
            "face_feature": "man"
        },
        {
            "filename": "sample_voter_card_priya.png",
            "epic_no": "DLX9842103",
            "name": "Priya Patel",
            "relative": "Suresh Bhai Patel",
            "gender": "Female",
            "age": "29",
            "address": "House No. 12B, Green Park Extension, New Delhi - 110016",
            "avatar_color": "#be185d",
            "face_feature": "woman"
        },
        {
            "filename": "sample_voter_card_anil.png",
            "epic_no": "MHR4501928",
            "name": "Anil Deshmukh",
            "relative": "Vasant Rao Deshmukh",
            "gender": "Male",
            "age": "45",
            "address": "Bungalow 7, Shivaji Park Road No 3, Dadar West, Mumbai - 400028",
            "avatar_color": "#047857",
            "face_feature": "man"
        }
    ]
    
    created_paths = []
    
    for s in samples:
        card_w, card_h = 750, 480
        img = Image.new("RGB", (card_w, card_h), "#ffffff")
        draw = ImageDraw.Draw(img)
        
        # Outer Card Border & Header Banner
        draw.rounded_rectangle([10, 10, card_w - 10, card_h - 10], radius=16, outline="#cbd5e1", width=3)
        draw.rounded_rectangle([12, 12, card_w - 12, 90], radius=14, fill="#0f172a")
        
        # Header text
        draw.text((30, 24), "ELECTION COMMISSION OF INDIA", fill="#38bdf8", font=None)
        draw.text((30, 48), "ELECTOR PHOTO IDENTITY CARD", fill="#ffffff", font=None)
        draw.text((card_w - 200, 36), f"EPIC: {s['epic_no']}", fill="#facc15", font=None)
        
        # Photo Frame (Right side)
        photo_x, photo_y, photo_w, photo_h = card_w - 210, 120, 175, 220
        draw.rectangle([photo_x - 3, photo_y - 3, photo_x + photo_w + 3, photo_y + photo_h + 3], outline="#0284c7", width=2)
        draw.rectangle([photo_x, photo_y, photo_x + photo_w, photo_y + photo_h], fill=s["avatar_color"])
        
        # Draw stylized portrait face in photo box
        face_cx = photo_x + photo_w // 2
        face_cy = photo_y + 80
        # Head
        draw.ellipse([face_cx - 36, face_cy - 44, face_cx + 36, face_cy + 44], fill="#fde047")
        # Hair
        draw.chord([face_cx - 38, face_cy - 52, face_cx + 38, face_cy + 10], 180, 360, fill="#1e293b")
        # Eyes
        draw.ellipse([face_cx - 16, face_cy - 8, face_cx - 8, face_cy], fill="#0f172a")
        draw.ellipse([face_cx + 8, face_cy - 8, face_cx + 16, face_cy], fill="#0f172a")
        # Smile
        draw.arc([face_cx - 14, face_cy + 6, face_cx + 14, face_cy + 22], 0, 180, fill="#0f172a", width=2)
        # Shoulders / Bust
        draw.ellipse([face_cx - 65, photo_y + 140, face_cx + 65, photo_y + 270], fill="#f8fafc")
        
        # Details on Left
        text_x = 40
        y_pos = 120
        line_gap = 36
        
        fields = [
            ("Elector's Name:", s["name"]),
            ("Father's Name:", s["relative"]),
            ("Sex / Gender:", f"{s['gender']}    |    Age: {s['age']} Years"),
            ("Address:", s["address"][:48]),
            ("", s["address"][48:96] if len(s["address"]) > 48 else "")
        ]
        
        for label, val in fields:
            if label:
                draw.text((text_x, y_pos), label, fill="#64748b", font=None)
                draw.text((text_x + 150, y_pos), val, fill="#0f172a", font=None)
            elif val:
                draw.text((text_x + 150, y_pos), val, fill="#0f172a", font=None)
            y_pos += line_gap
            
        # Security hologram badge
        draw.ellipse([card_w - 180, card_h - 100, card_w - 90, card_h - 30], fill="#e0e7ff", outline="#6366f1", width=2)
        draw.text((card_w - 168, card_h - 72), "VERIFIED", fill="#4338ca", font=None)
        
        # Bottom Bar
        draw.rounded_rectangle([12, card_h - 36, card_w - 12, card_h - 12], radius=8, fill="#f1f5f9")
        draw.text((30, card_h - 30), f"Official Electoral Roll Document  |  Valid Identification", fill="#64748b", font=None)
        
        target_path = SAMPLES_DIR / s["filename"]
        img.save(target_path, "PNG")
        created_paths.append(target_path)
        
    return created_paths

if __name__ == "__main__":
    init_voter_database()
    samples = generate_sample_id_cards()
    print(f"[OK] Voter database created & {len(samples)} sample cards generated.")
