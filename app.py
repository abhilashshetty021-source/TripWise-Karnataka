from flask import Flask, render_template, request, jsonify
from datetime import date, datetime
from pathlib import Path
import json, random

app = Flask(__name__)
BASE = Path(__file__).parent
FEEDBACK_FILE = BASE / 'data' / 'feedback.json'

# Curated destination directory covering major attractions across Karnataka.
# Coordinates are approximate map pins; verify local details before travel.
PLACES = [
 {"id":"mysore-palace","name":"Mysuru Palace","district":"Mysuru","category":"Heritage","lat":12.3052,"lon":76.6552,"best":"October–March","duration":"2–3 hours","description":"A celebrated royal palace known for its Indo-Saracenic architecture and illuminated evenings.","tips":"Check illumination timings and festival-day crowd advisories.","image":"https://images.unsplash.com/photo-1600100397608-f0107e6d6d4a?auto=format&fit=crop&w=1000&q=85"},
 {"id":"chamundi-hills","name":"Chamundi Hills","district":"Mysuru","category":"Nature & Spiritual","lat":12.2720,"lon":76.6700,"best":"October–February","duration":"2–3 hours","description":"Hilltop temple and panoramic views over Mysuru.","tips":"Start early; road and steps can be busy on weekends.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"brindavan-gardens","name":"Brindavan Gardens","district":"Mandya","category":"Garden","lat":12.4218,"lon":76.5729,"best":"October–February","duration":"2–3 hours","description":"Terraced gardens beside the Krishnaraja Sagar dam.","tips":"Confirm fountain-show timings before travelling.","image":"https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?auto=format&fit=crop&w=1000&q=85"},
 {"id":"hampi","name":"Hampi Group of Monuments","district":"Vijayanagara","category":"Heritage","lat":15.3350,"lon":76.4600,"best":"November–February","duration":"1–2 days","description":"Vast UNESCO-listed ruins, temples, boulder landscapes and the Vijayanagara capital remains.","tips":"Carry water, sun protection and comfortable footwear.","image":"https://images.unsplash.com/photo-1600100397608-f0107e6d6d4a?auto=format&fit=crop&w=1000&q=85"},
 {"id":"virupaksha","name":"Virupaksha Temple","district":"Vijayanagara","category":"Spiritual","lat":15.3350,"lon":76.4607,"best":"November–February","duration":"1–2 hours","description":"Historic temple that remains an active place of worship in Hampi.","tips":"Dress respectfully and check temple timings.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"badami-caves","name":"Badami Cave Temples","district":"Bagalkote","category":"Heritage","lat":15.9149,"lon":75.6768,"best":"October–March","duration":"2–3 hours","description":"Rock-cut cave temples overlooking the Agastya lake.","tips":"The steps are steep in places; wear grippy footwear.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"pattadakal","name":"Pattadakal Monuments","district":"Bagalkote","category":"Heritage","lat":15.9488,"lon":75.8160,"best":"October–March","duration":"1–2 hours","description":"UNESCO-recognised temple complex showcasing early Chalukyan architecture.","tips":"Combine with Aihole and Badami for a heritage circuit.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"aihole","name":"Aihole Temples","district":"Bagalkote","category":"Heritage","lat":16.0188,"lon":75.8790,"best":"October–March","duration":"2 hours","description":"An important early Chalukyan temple-town with many architectural experiments.","tips":"Plan a local guide for context across the monuments.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"jog-falls","name":"Jog Falls","district":"Shivamogga","category":"Waterfall","lat":14.2290,"lon":74.8120,"best":"July–January","duration":"2–4 hours","description":"One of India's best-known waterfalls, especially dramatic in the monsoon and post-monsoon season.","tips":"Viewpoint access and steps may be restricted during heavy rain.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"murudeshwar","name":"Murudeshwar Temple & Beach","district":"Uttara Kannada","category":"Coastal & Spiritual","lat":14.0940,"lon":74.4845,"best":"October–March","duration":"2–4 hours","description":"Seaside temple complex with a towering Shiva statue and coastal views.","tips":"Check sea conditions and follow beach safety flags.","image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=85"},
 {"id":"gokarna","name":"Gokarna Beaches","district":"Uttara Kannada","category":"Beach","lat":14.5479,"lon":74.3188,"best":"October–March","duration":"1 day","description":"Coastal town known for Om, Kudle and other beaches.","tips":"Avoid swimming during rough seas and monsoon warnings.","image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=85"},
 {"id":"dandeli","name":"Dandeli Wildlife & River","district":"Uttara Kannada","category":"Adventure & Wildlife","lat":15.2470,"lon":74.6290,"best":"October–May","duration":"1–2 days","description":"Forests, Kali River experiences and wildlife-oriented activities.","tips":"Use authorised operators and follow wildlife rules.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"coorg","name":"Madikeri & Coorg","district":"Kodagu","category":"Hill Station","lat":12.4244,"lon":75.7382,"best":"October–March","duration":"2–3 days","description":"Coffee country with viewpoints, plantations and forested hills.","tips":"Monsoon travel can involve heavy rain and slippery roads.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"abbey-falls","name":"Abbey Falls","district":"Kodagu","category":"Waterfall","lat":12.4588,"lon":75.7240,"best":"July–January","duration":"1–2 hours","description":"A forest-fringed waterfall near Madikeri.","tips":"Stay behind barriers; rocks and paths can be slippery.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"chikmagalur","name":"Chikkamagaluru","district":"Chikkamagaluru","category":"Hill Station","lat":13.3161,"lon":75.7720,"best":"September–March","duration":"2–3 days","description":"Coffee estates, mountain viewpoints and trekking routes.","tips":"Check access permits and weather for high-altitude routes.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"mullayanagiri","name":"Mullayanagiri Peak","district":"Chikkamagaluru","category":"Trekking","lat":13.3900,"lon":75.7190,"best":"September–February","duration":"3–5 hours","description":"Karnataka's highest peak with sweeping Western Ghats views.","tips":"Start early and avoid exposed trails in storms or dense fog.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kemmanagundi","name":"Kemmanagundi","district":"Chikkamagaluru","category":"Hill Station","lat":13.5500,"lon":75.7700,"best":"September–February","duration":"1 day","description":"Hill retreat with gardens, viewpoints and nearby waterfalls.","tips":"Road conditions can change in the rainy season.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"belur","name":"Chennakeshava Temple, Belur","district":"Hassan","category":"Heritage","lat":13.1650,"lon":75.8650,"best":"October–March","duration":"1–2 hours","description":"Hoysala temple celebrated for intricate stone carvings.","tips":"Allow time to study the sculptural details.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"halebidu","name":"Hoysaleswara Temple, Halebidu","district":"Hassan","category":"Heritage","lat":13.2128,"lon":75.9947,"best":"October–March","duration":"1–2 hours","description":"Masterpiece of Hoysala architecture with richly carved exterior walls.","tips":"Combine with Belur on the same heritage day trip.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"shravanabelagola","name":"Shravanabelagola","district":"Hassan","category":"Spiritual & Heritage","lat":12.8570,"lon":76.4880,"best":"October–February","duration":"2–4 hours","description":"Historic Jain pilgrimage centre with the Bahubali monolith.","tips":"The hill climb has many steps; carry water.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"nandi-hills","name":"Nandi Hills","district":"Chikkaballapur","category":"Hill Station","lat":13.3702,"lon":77.6835,"best":"October–February","duration":"3–5 hours","description":"Popular hilltop sunrise destination near Bengaluru.","tips":"Check entry slots and arrive early on weekends.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"bannerghatta","name":"Bannerghatta Biological Park","district":"Bengaluru Urban","category":"Wildlife","lat":12.8000,"lon":77.5770,"best":"October–February","duration":"4–6 hours","description":"Biological park with safari and nature education experiences.","tips":"Book official safari tickets and check animal-area schedules.","image":"https://images.unsplash.com/photo-1472396961693-142e6e269027?auto=format&fit=crop&w=1000&q=85"},
 {"id":"cubbon","name":"Cubbon Park","district":"Bengaluru Urban","category":"Garden","lat":12.9763,"lon":77.5929,"best":"October–February","duration":"1–3 hours","description":"Large green lung in central Bengaluru with walking paths and heritage buildings.","tips":"Check park access rules and event closures.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"vidhana-soudha","name":"Vidhana Soudha Viewpoint","district":"Bengaluru Urban","category":"Architecture","lat":12.9797,"lon":77.5907,"best":"Year-round","duration":"30–60 minutes","description":"Iconic Bengaluru legislative building; admire from public viewing areas.","tips":"Public entry is restricted; follow security directions.","image":"https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1000&q=85"},
 {"id":"lalbagh","name":"Lalbagh Botanical Garden","district":"Bengaluru Urban","category":"Garden","lat":12.9507,"lon":77.5848,"best":"Year-round","duration":"2–3 hours","description":"Historic botanical garden known for its glass house and plant collections.","tips":"Flower shows can attract larger crowds; check dates.","image":"https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?auto=format&fit=crop&w=1000&q=85"},
 {"id":"srirangapatna","name":"Srirangapatna Heritage Circuit","district":"Mandya","category":"Heritage","lat":12.4210,"lon":76.6930,"best":"October–March","duration":"3–5 hours","description":"Island town with forts, monuments and riverine landscapes.","tips":"Check opening days for individual monuments.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"shivanasamudra","name":"Shivanasamudra Falls","district":"Mandya","category":"Waterfall","lat":12.3010,"lon":77.1740,"best":"July–January","duration":"2–3 hours","description":"Twin waterfall viewpoints on the Kaveri River.","tips":"Follow barricades and local safety instructions.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"udupi-krishna","name":"Sri Krishna Matha","district":"Udupi","category":"Spiritual","lat":13.3409,"lon":74.7421,"best":"October–March","duration":"1–2 hours","description":"Renowned temple and pilgrimage centre in Udupi.","tips":"Check darshan timings and dress requirements.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kapu","name":"Kapu Lighthouse Beach","district":"Udupi","category":"Beach","lat":13.2210,"lon":74.7410,"best":"October–March","duration":"2–3 hours","description":"Scenic beach with a historic lighthouse.","tips":"Lighthouse access may have specific opening hours.","image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=85"},
 {"id":"st-marys","name":"St. Mary's Island","district":"Udupi","category":"Island & Beach","lat":13.3810,"lon":74.6730,"best":"October–May","duration":"3–4 hours","description":"Island known for distinctive columnar basalt rock formations.","tips":"Boat services are weather-dependent; swimming may be restricted.","image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=85"},
 {"id":"karwar","name":"Karwar Beach & Tagore Beach","district":"Uttara Kannada","category":"Beach","lat":14.8136,"lon":74.1297,"best":"October–March","duration":"2–4 hours","description":"Coastal city with beaches and views of the Arabian Sea.","tips":"Follow lifeguard advice and local sea warnings.","image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=85"},
 {"id":"yellapur","name":"Sathodi Falls","district":"Uttara Kannada","category":"Waterfall","lat":14.9810,"lon":74.7680,"best":"August–January","duration":"2–4 hours","description":"Forest waterfall in the Western Ghats region.","tips":"Use local guidance; access roads can be rough.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kudremukh","name":"Kudremukh National Park","district":"Chikkamagaluru","category":"Wildlife & Trekking","lat":13.1720,"lon":75.2500,"best":"October–February","duration":"1 day","description":"Protected Western Ghats landscape with grasslands and trekking routes.","tips":"Trekking requires permissions; check current forest rules.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"agumbe","name":"Agumbe Rainforest","district":"Shivamogga","category":"Nature","lat":13.5080,"lon":75.0900,"best":"October–February","duration":"1 day","description":"Rainforest region famed for sunsets, biodiversity and monsoon landscapes.","tips":"Expect heavy rain in monsoon; use designated viewpoints.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"karkala","name":"Gommateshwara, Karkala","district":"Udupi","category":"Heritage & Spiritual","lat":13.2020,"lon":74.9890,"best":"October–February","duration":"1–2 hours","description":"Historic Jain monolith and pilgrimage site.","tips":"Respect worship practices and local visitor guidance.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"bidar-fort","name":"Bidar Fort","district":"Bidar","category":"Heritage","lat":17.9149,"lon":77.5301,"best":"October–February","duration":"2–3 hours","description":"Historic fort complex associated with the Bahmani and Barid Shahi periods.","tips":"Carry water in warmer months and check monument access.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"gulbarga-fort","name":"Kalaburagi Fort & Jama Masjid","district":"Kalaburagi","category":"Heritage","lat":17.3290,"lon":76.8343,"best":"October–February","duration":"2 hours","description":"Historic fort and mosque reflecting Deccan architecture.","tips":"Dress respectfully at religious sites.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"vijayapura-gol","name":"Gol Gumbaz","district":"Vijayapura","category":"Heritage","lat":16.8302,"lon":75.7100,"best":"October–February","duration":"1–2 hours","description":"Famous mausoleum with a monumental dome and whispering gallery.","tips":"Avoid peak afternoon heat and check entry timings.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"lakkundi","name":"Lakkundi Heritage Village","district":"Gadag","category":"Heritage","lat":15.3930,"lon":75.7360,"best":"October–February","duration":"2–3 hours","description":"Historic settlement known for temples, stepwells and inscriptions.","tips":"Combine with nearby Gadag heritage sites.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"itra","name":"Kudala Sangama","district":"Bagalkote","category":"Spiritual & Heritage","lat":16.2060,"lon":75.1200,"best":"October–February","duration":"2–3 hours","description":"Pilgrimage site at the confluence of the Krishna and Malaprabha rivers.","tips":"Check river and local weather conditions before visiting.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"ranganathittu","name":"Ranganathittu Bird Sanctuary","district":"Mandya","category":"Wildlife","lat":12.4240,"lon":76.6580,"best":"November–June","duration":"2–3 hours","description":"Riverine bird sanctuary known for boat rides and nesting birds.","tips":"Boat rides and access depend on water and wildlife conditions.","image":"https://images.unsplash.com/photo-1472396961693-142e6e269027?auto=format&fit=crop&w=1000&q=85"},
 {"id":"bandipur","name":"Bandipur Tiger Reserve","district":"Chamarajanagar","category":"Wildlife","lat":11.6670,"lon":76.6290,"best":"October–May","duration":"1–2 days","description":"Protected forest landscape with authorised wildlife safari options.","tips":"Use official safari services; never feed or approach wildlife.","image":"https://images.unsplash.com/photo-1472396961693-142e6e269027?auto=format&fit=crop&w=1000&q=85"},
 {"id":"nagarhole","name":"Nagarahole National Park","district":"Kodagu / Mysuru","category":"Wildlife","lat":12.0000,"lon":76.1000,"best":"October–May","duration":"1–2 days","description":"Forest reserve known for biodiversity and regulated safaris.","tips":"Safari availability is limited and subject to forest rules.","image":"https://images.unsplash.com/photo-1472396961693-142e6e269027?auto=format&fit=crop&w=1000&q=85"},
 {"id":"biligiri","name":"Biligiri Ranganatha Hills (BR Hills)","district":"Chamarajanagar","category":"Nature & Wildlife","lat":11.9700,"lon":77.1400,"best":"October–March","duration":"1–2 days","description":"Hill and forest landscape with temple and eco-tourism experiences.","tips":"Check forest access and accommodation availability.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"savandurga","name":"Savandurga Hills","district":"Ramanagara","category":"Trekking","lat":12.9230,"lon":77.2920,"best":"October–February","duration":"3–5 hours","description":"Large monolithic hill popular for trekking and day trips.","tips":"Trek only on permitted routes; avoid wet rock in monsoon.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"ramanagara","name":"Ramanagara Hills","district":"Ramanagara","category":"Nature & Adventure","lat":12.7200,"lon":77.2800,"best":"October–February","duration":"3–5 hours","description":"Rocky hill landscape popular for climbing, birding and outdoor trips.","tips":"Use authorised guides and avoid climbing without safety gear.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"mekedatu","name":"Mekedatu & Sangama","district":"Ramanagara","category":"Nature","lat":12.2760,"lon":77.4200,"best":"October–February","duration":"Half day","description":"Scenic river gorge and confluence area.","tips":"River currents can be dangerous; obey closures and safety barriers.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kittur-fort","name":"Kittur Fort & Palace","district":"Belagavi","category":"Heritage","lat":15.5910,"lon":74.7820,"best":"October–February","duration":"1–2 hours","description":"Historic site associated with Rani Chennamma and the Kittur resistance.","tips":"Check local museum and site opening hours.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"gokak-falls","name":"Gokak Falls","district":"Belagavi","category":"Waterfall","lat":16.1740,"lon":74.8230,"best":"July–January","duration":"1–2 hours","description":"Waterfall on the Ghataprabha River with a dramatic gorge setting.","tips":"Avoid unsafe edges, especially during high flow.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"dharwad","name":"Dharwad Heritage & Cultural Circuit","district":"Dharwad","category":"Culture","lat":15.4589,"lon":75.0078,"best":"October–February","duration":"Half day","description":"Cultural city known for music, education and regional heritage.","tips":"Ask local tourism information centres for current event listings.","image":"https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1000&q=85"},
 {"id":"siddhaganga","name":"Siddaganga Math","district":"Tumakuru","category":"Spiritual","lat":13.3420,"lon":77.1010,"best":"Year-round","duration":"1–2 hours","description":"Important spiritual and educational institution near Tumakuru.","tips":"Respect campus and visitor guidelines.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"melukote","name":"Melukote Cheluvanarayana Temple","district":"Mandya","category":"Spiritual & Heritage","lat":12.6630,"lon":76.6480,"best":"October–March","duration":"2–3 hours","description":"Historic temple town set on a hill with traditional streets and views.","tips":"Check festival dates and temple timings.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kukke","name":"Kukke Subramanya Temple","district":"Dakshina Kannada","category":"Spiritual","lat":12.6650,"lon":75.6150,"best":"October–March","duration":"2–4 hours","description":"Major pilgrimage destination in the Western Ghats foothills.","tips":"Check seva booking, dress code and ritual schedules.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"mangaluru-panambur","name":"Panambur Beach","district":"Dakshina Kannada","category":"Beach","lat":12.9340,"lon":74.8060,"best":"October–March","duration":"2–3 hours","description":"Popular urban beach near Mangaluru.","tips":"Use designated swimming zones and follow lifeguard instructions.","image":"https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=1000&q=85"},
 {"id":"dharmasthala","name":"Dharmasthala Manjunatha Temple","district":"Dakshina Kannada","category":"Spiritual","lat":12.9500,"lon":75.3800,"best":"October–March","duration":"2–4 hours","description":"Renowned pilgrimage centre in the Western Ghats region.","tips":"Expect queues on weekends and festival days.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kavaledurga","name":"Kavaledurga Fort","district":"Shivamogga","category":"Trekking & Heritage","lat":13.8600,"lon":74.9800,"best":"October–February","duration":"3–4 hours","description":"Hilltop fort ruins surrounded by forested landscapes.","tips":"Trek with daylight and suitable footwear.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"kundadri","name":"Kundadri Hill","district":"Shivamogga","category":"Nature & Spiritual","lat":13.6900,"lon":75.1600,"best":"October–February","duration":"2–3 hours","description":"Scenic hilltop Jain site with panoramic Western Ghats views.","tips":"Fog and rain can reduce visibility; drive carefully.","image":"https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"ankola","name":"Apsarakonda Falls & Beach","district":"Uttara Kannada","category":"Waterfall & Beach","lat":14.2910,"lon":74.4270,"best":"October–February","duration":"2–3 hours","description":"Coastal nature spot combining a small waterfall and beach setting.","tips":"Check access and sea conditions locally.","image":"https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&w=1000&q=85"},
 {"id":"supa-dam","name":"Supa Dam Viewpoint","district":"Uttara Kannada","category":"Nature","lat":15.1800,"lon":74.5200,"best":"October–February","duration":"1–2 hours","description":"Scenic reservoir landscape in the Kali river region.","tips":"Access may be restricted around dam infrastructure.","image":"https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&w=1000&q=85"},
 {"id":"karnataka-chitradurga","name":"Chitradurga Fort","district":"Chitradurga","category":"Heritage","lat":14.2251,"lon":76.3980,"best":"October–February","duration":"3–4 hours","description":"Impressive hill fort with gateways, temples and defensive architecture.","tips":"There is considerable walking and climbing; start early.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"davangere-kunduvada","name":"Kunduvada Kere","district":"Davanagere","category":"Lake & Nature","lat":14.4660,"lon":75.9200,"best":"October–February","duration":"1–2 hours","description":"Local lake and open landscape popular for relaxed visits.","tips":"Check local access and avoid littering.","image":"https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?auto=format&fit=crop&w=1000&q=85"},
 {"id":"raichur-fort","name":"Raichur Fort","district":"Raichur","category":"Heritage","lat":16.2100,"lon":77.3560,"best":"October–February","duration":"1–2 hours","description":"Historic fort associated with the Deccan's layered history.","tips":"Visit in cooler hours and check local access.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"yadgir-fort","name":"Yadgir Fort","district":"Yadgir","category":"Heritage","lat":16.7700,"lon":77.1370,"best":"October–February","duration":"1–2 hours","description":"Hilltop fort remains overlooking the surrounding town.","tips":"Wear sturdy footwear for uneven paths.","image":"https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=1000&q=85"},
 {"id":"koppal-ananthashayana","name":"Ananthashayana Temple","district":"Koppal","category":"Spiritual & Heritage","lat":15.3500,"lon":76.1550,"best":"October–February","duration":"1 hour","description":"Historic temple site in the Koppal region.","tips":"Check local temple opening times before visiting.","image":"https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&w=1000&q=85"},
 {"id":"hassan-shettihalli","name":"Shettihalli Rosary Church","district":"Hassan","category":"Heritage","lat":13.0900,"lon":76.1000,"best":"October–February","duration":"1–2 hours","description":"Atmospheric abandoned church structure near the Hemavati reservoir.","tips":"Water levels affect access; do not enter unsafe structures.","image":"https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1000&q=85"},
 {"id":"ramadevara-betta","name":"Ramadevara Betta Vulture Sanctuary","district":"Ramanagara","category":"Wildlife & Trekking","lat":12.7180,"lon":77.2790,"best":"October–February","duration":"2–3 hours","description":"Rocky hill sanctuary known for vulture conservation and views.","tips":"Follow sanctuary rules and avoid disturbing wildlife.","image":"https://images.unsplash.com/photo-1472396961693-142e6e269027?auto=format&fit=crop&w=1000&q=85"}
]

DISTRICTS = sorted({p['district'] for p in PLACES})

def crowd_score(place, visit_date):
    d = date.fromisoformat(visit_date)
    # Transparent demo heuristic: weekend + seasonal/festival windows + destination popularity.
    score = 30
    if d.weekday() >= 5: score += 22
    if d.month in (4, 5, 10, 11, 12): score += 13
    if d.month in (7, 8): score -= 5
    if place['category'] in ('Heritage', 'Spiritual', 'Beach'): score += 8
    if place['id'] in ('mysore-palace','hampi','nandi-hills','gokarna','coorg'): score += 10
    if d.month == 10 and place['district'] in ('Mysuru','Mandya'): score += 12
    # Stable deterministic variation by place/date (not random on each refresh).
    seed = sum(map(ord, place['id'])) + int(d.strftime('%Y%m%d'))
    score += random.Random(seed).randint(-7, 7)
    score = max(8, min(98, score))
    level = 'Low' if score <= 35 else 'Medium' if score <= 70 else 'High'
    return {'score':score, 'level':level}

@app.route('/')
def home():
    return render_template('index.html', places=PLACES, districts=DISTRICTS, today=date.today().isoformat())

@app.route('/api/places')
def api_places():
    return jsonify({'places':PLACES,'districts':DISTRICTS})

@app.route('/api/predict', methods=['POST'])
def predict():
    data = request.get_json(silent=True) or {}
    place = next((p for p in PLACES if p['id'] == data.get('place_id')), None)
    visit_date = data.get('visit_date','')
    if not place: return jsonify({'error':'Select a valid destination.'}), 400
    try:
        d = date.fromisoformat(visit_date)
        if d < date.today(): return jsonify({'error':'Choose today or a future date.'}), 400
    except ValueError: return jsonify({'error':'Enter a valid visit date.'}), 400
    result = crowd_score(place, visit_date)
    result.update({'place':place['name'],'date':d.strftime('%d %B %Y'),'weekday':d.strftime('%A'),
                   'note':'Indicative demo estimate using a transparent calendar heuristic. Not live visitor counts or a trained ML model.'})
    return jsonify(result)

@app.route('/api/best-dates', methods=['POST'])
def best_dates():
    data = request.get_json(silent=True) or {}
    place = next((p for p in PLACES if p['id'] == data.get('place_id')), None)
    if not place: return jsonify({'error':'Select a valid destination.'}), 400
    start = date.today()
    results=[]
    for offset in range(0, 31):
        d = date.fromordinal(start.toordinal()+offset)
        s = crowd_score(place, d.isoformat())
        results.append({'date':d.isoformat(),'label':d.strftime('%a, %d %b'),'score':s['score'],'level':s['level']})
    return jsonify(sorted(results,key=lambda x:(x['score'],x['date']))[:5])

@app.route('/api/feedback/<place_id>')
def get_feedback(place_id):
    place = next((p for p in PLACES if p['id']==place_id),None)
    if not place: return jsonify({'error':'Destination not found'}),404
    stored = json.loads(FEEDBACK_FILE.read_text()) if FEEDBACK_FILE.exists() else {}
    # Clearly labelled seed examples so the dashboard isn't empty in a college demo.
    sample = [
      {'name':'Sample visitor','rating':5,'comment':'Beautiful place. Plan enough time to explore and arrive early.','date':'Demo feedback'},
      {'name':'Sample visitor','rating':4,'comment':'Great experience. Check local timings before travelling.','date':'Demo feedback'},
      {'name':'Sample visitor','rating':4,'comment':'Scenery was lovely; weekends can feel busier.','date':'Demo feedback'}
    ]
    items = stored.get(place_id, []) + sample
    avg = round(sum(x['rating'] for x in items)/len(items),1)
    return jsonify({'items':items,'average':avg,'count':len(items),'is_demo':len(stored.get(place_id,[]))==0})

@app.route('/api/feedback', methods=['POST'])
def add_feedback():
    data = request.get_json(silent=True) or {}
    place_id = data.get('place_id','')
    if not any(p['id']==place_id for p in PLACES): return jsonify({'error':'Invalid destination.'}),400
    name = (data.get('name') or 'Visitor').strip()[:40]
    comment = (data.get('comment') or '').strip()[:500]
    try: rating = int(data.get('rating'))
    except (TypeError,ValueError): rating=0
    if rating not in range(1,6) or len(comment)<4: return jsonify({'error':'Give a 1–5 rating and a short comment.'}),400
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    stored = json.loads(FEEDBACK_FILE.read_text()) if FEEDBACK_FILE.exists() else {}
    stored.setdefault(place_id,[]).insert(0,{'name':name or 'Visitor','rating':rating,'comment':comment,'date':datetime.now().strftime('%d %b %Y')})
    FEEDBACK_FILE.write_text(json.dumps(stored,indent=2),encoding='utf-8')
    return jsonify({'ok':True,'message':'Thanks! Your feedback has been added.'})

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False,
        use_reloader=False
    )
