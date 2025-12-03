"""
Location data for ML extractor
"""

# List of major Indian cities
CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Ahmedabad", "Chennai", "Kolkata",
    "Surat", "Pune", "Jaipur", "Lucknow", "Kanpur", "Nagpur", "Indore", "Thane",
    "Bhopal", "Visakhapatnam", "Patna", "Vadodara", "Ghaziabad", "Ludhiana", "Agra",
    "Nashik", "Faridabad", "Meerut", "Rajkot", "Kalyan", "Vasai", "Varanasi",
    "Coimbatore", "Kochi", "Madurai", "Vijayawada", "Mysore", "Ranchi", "Jodhpur",
    "Guwahati", "Chandigarh", "Gwalior", "Thiruvananthapuram", "Hubli", "Jabalpur",
    "Dhanbad", "Amritsar", "Raipur", "Allahabad", "Howrah", "Aurangabad", "Jalandhar",
    "Bhilai", "Solapur", "Tiruchirappalli", "Bareilly", "Moradabad", "Tiruppur"
]

# List of Indian states and union territories
STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana",
    "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
]

# Mapping of state abbreviations to full names
STATE_ABBREVIATIONS = {
    "AP": "Andhra Pradesh",
    "AR": "Arunachal Pradesh",
    "AS": "Assam",
    "BR": "Bihar",
    "CG": "Chhattisgarh",
    "GA": "Goa",
    "GJ": "Gujarat",
    "HR": "Haryana",
    "HP": "Himachal Pradesh",
    "JH": "Jharkhand",
    "KA": "Karnataka",
    "KL": "Kerala",
    "MP": "Madhya Pradesh",
    "MH": "Maharashtra",
    "MN": "Manipur",
    "ML": "Meghalaya",
    "MZ": "Mizoram",
    "NL": "Nagaland",
    "OD": "Odisha",
    "PB": "Punjab",
    "RJ": "Rajasthan",
    "SK": "Sikkim",
    "TN": "Tamil Nadu",
    "TS": "Telangana",
    "TR": "Tripura",
    "UP": "Uttar Pradesh",
    "UK": "Uttarakhand",
    "WB": "West Bengal",
    "DL": "Delhi",
    "JK": "Jammu and Kashmir"
}

# Mapping of utility companies to states
UTILITY_COMPANIES = {
    "MSEDCL": "Maharashtra",
    "BESCOM": "Karnataka",
    "TATA Power": "Maharashtra",
    "KSEB": "Kerala",
    "TNEB": "Tamil Nadu",
    "BSES": "Delhi",
    "PSPCL": "Punjab",
    "UPPCL": "Uttar Pradesh",
    "WBSEDCL": "West Bengal",
    "APDCL": "Assam",
    "TSPDCL": "Telangana",
    "GESCOM": "Karnataka",
    "DHBVN": "Haryana",
    "JVVNL": "Rajasthan",
    "MPPKVVCL": "Madhya Pradesh",
    "CESC": "West Bengal",
    "Adani Electricity": "Maharashtra",
    "Torrent Power": "Gujarat",
    "UGVCL": "Gujarat",
    "PGVCL": "Gujarat",
    "DGVCL": "Gujarat",
    "MGVCL": "Gujarat",
    "NESCO": "Odisha",
    "WESCO": "Odisha",
    "SOUTHCO": "Odisha",
    "CESU": "Odisha"
}
