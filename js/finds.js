// Places to land and things to discover.
export const PLACES = [ // name, note, lon, lat, heading (deg, 0 = north), tier
  ['Gateway of India', 'Apollo Bunder, the harbour and the Taj', 72.83395, 18.92235, 120, 1], ['Marine Drive', 'The Queen’s Necklace at Churchgate', 72.8236, 18.9355, 350, 1], ['CSMT', 'The great Victorian terminus', 72.83465, 18.93925, 60, 1], ['Bandra–Worli Sea Link', 'No bikes allowed. Except yours.', 72.8176, 19.0326, 195, 1], ['Bandra Bandstand', 'Sea, selfies and star bungalows', 72.8195, 19.0466, 190, 1], ['Juhu Beach', 'Chowpatty, pav bhaji, sunset', 72.8268, 19.1005, 200, 1], ['Dharavi', 'The city inside the city', 72.8553, 19.0425, 40, 1], ['BKC', 'Glass, suits and wide roads', 72.8655, 19.0650, 90, 1], ['Powai Lake', 'Hiranandani towers on the water', 72.9060, 19.1215, 250, 1], ['Vashi', 'Across the creek, Navi Mumbai', 72.9985, 19.0770, 90, 1], ['CBD Belapur', 'Navi Mumbai’s planned heart', 73.0395, 19.0190, 60, 1], ['Kharghar', 'Hills, Central Park, long straight roads', 73.0670, 19.0380, 40, 1], ['Thane Talao Pali', 'The lake in the old town', 72.9745, 19.1945, 0, 1],
  ['Haji Ali', 'The dargah on the tide line', 72.8118, 18.9790, 350, 2], ['Dadar', 'Flowers, trains and everyone', 72.8430, 19.0185, 10, 2], ['Colaba Causeway', 'Bargains and café tables', 72.8315, 18.9190, 200, 2], ['Kala Ghoda', 'Galleries under the clock tower', 72.8318, 18.9285, 340, 2], ['Malabar Hill', 'The bay from above', 72.8045, 18.9555, 170, 2], ['Worli Sea Face', 'A long curve of salt wind', 72.8152, 19.0085, 350, 2], ['Mohammed Ali Road', 'Kebabs after dark', 72.8337, 18.9540, 0, 2], ['Andheri', 'Western Express rush', 72.8475, 19.1195, 0, 2], ['Versova', 'Fishing boats and film people', 72.8130, 19.1330, 0, 2], ['Borivali', 'Gate to the national park', 72.8590, 19.2290, 80, 2], ['Goregaon', 'Film City Road', 72.8640, 19.1640, 90, 2], ['Chembur', 'Diamond Garden and big trees', 72.8995, 19.0560, 60, 2], ['Ghatkopar', 'Metro meets local', 72.9085, 19.0865, 30, 2], ['Mulund', 'Under the Yeoor hills', 72.9560, 19.1720, 20, 2], ['Palm Beach Road', 'Navi Mumbai’s fastest curve', 73.0110, 19.0380, 160, 2], ['Nerul', 'Seawoods and flamingos', 73.0170, 19.0330, 150, 2], ['Airoli', 'Bridge, creek, IT parks', 72.9985, 19.1585, 0, 2], ['Panvel', 'Where the highways begin', 73.1095, 18.9905, 90, 2], ['Gorai', 'Mangroves and a slow road', 72.7985, 19.2350, 0, 2], ['Aarey Colony', 'A forest with a milk bar', 72.8790, 19.1500, 60, 2], ['Mahim Causeway', 'Creek, church, fort', 72.8395, 19.0425, 0, 2]
];
const at = (lon, lat, r) => ({ lon, lat, r });
export const FINDS = [ // id, title, hint, line shown when found, rule
  ['gate', 'Built for one visit', 'An arch for a king who had already left by the time it was finished.', 'George V walked under a cardboard version in 1911. The stone one took thirteen more years.', at(72.8346, 18.9222, 75)],
  ['csmt', 'Three million by lunch', 'Stand before the busiest gargoyles in Asia.', 'Look up: the stonework has monkeys, peacocks and at least one very tired clerk.', at(72.8349, 18.9399, 85)],
  ['neck', 'String of pearls', 'Ride the bay when the street lamps are on.', 'The Queen’s Necklace. Best seen from the hill, best felt from here.', { ...at(72.8236, 18.9380, 1100), night: 1 }],
  ['sealink', 'Technically a crime', 'Take a two-wheeler where two-wheelers may not go.', 'Eight lanes, 2,342 metres of cable-stayed deck, one bell.', { ...at(72.8166, 19.0330, 1900), deck: 1 }],
  ['trombay', 'Two cities, one creek', 'Cross the water into Navi Mumbai.', 'Older than you think, newer than it looks. Tolls do not apply to bells.', { ...at(72.9690, 19.0640, 900), deck: 1 }],
  ['haji', 'Tide table', 'A shrine you can only walk to twice a day.', 'At high tide the path vanishes. Nobody seems worried.', at(72.8112, 18.9800, 330)],
  ['clock', 'Rajabai’s time', 'Find the tower a son built so his mother could tell the hour.', 'She kept strict evening prayers and could not see a clock. So he gave her a bell.', at(72.8300, 18.9297, 150)],
  ['dharavi', 'A billion a year', 'The most industrious square mile you will ever ride.', 'Leather, pottery, papad, recycling. Everybody here is at work.', at(72.8545, 19.0410, 550)],
  ['mount', 'Candles shaped like wishes', 'Up the hill in Bandra, to the steps.', 'They sell wax houses, wax babies and wax visas.', at(72.8226, 19.0466, 160)],
  ['juhu', 'Butter, then bhaji', 'Go where the city meets the sea to eat.', 'The pav is an accompaniment to the butter.', at(72.8264, 19.0990, 420)],
  ['powai', 'Somebody has seen a crocodile', 'Look for the lake below the Roman columns.', 'Marsh crocodiles do live in Powai Lake. They avoid the traffic, like everybody.', at(72.9060, 19.1240, 700)],
  ['flamingo', 'Pink commuters', 'Ride the creek side at Nerul or Seawoods.', 'A lakh of flamingos come every winter and pay no deposit.', at(73.0080, 19.0180, 1500)],
  ['bkc', 'No parking since 1998', 'Glass towers where there used to be marsh.', 'Ten years ago a salt pan. Now a cappuccino costs ₹420.', at(72.8660, 19.0660, 550)],
  ['aarey', 'Leopard crossing', 'There is a forest inside the city.', 'Around fifty leopards share the city’s edge with you. They mostly come at night.', at(72.8790, 19.1500, 1300)],
  ['kala', 'The black horse', 'Down where the galleries are.', 'The horse was moved to a zoo in 1965. The name refused to go.', at(72.8322, 18.9280, 170)],
  ['mahim', 'Old Bandra fort light', 'Cross the causeway between the creek and the church.', 'Wednesday novena, every Wednesday, everybody.', at(72.8395, 19.0420, 380)],
  ['kharghar', 'Room to breathe', 'Find a road so wide it looks like a mistake.', 'Planned in 1970, and the plan is still here.', at(73.0670, 19.0400, 1500)],
  ['panvel', 'End of the line', 'As far south-east as the city goes.', 'Next stop Pune, Goa, or a very good misal.', at(73.1095, 18.9905, 1400)],
  ['bell5', 'Horn OK please', 'Ring your bell nine times without stopping to think.', 'You are now fluent.', { bell: 9 }],
  ['still', 'Bas, two minutes', 'Stop somewhere busy and do nothing at all for a while.', 'The rarest thing in Mumbai is a person standing still.', { still: 20 }],
  ['fast', 'Virar fast', 'Go flat out.', 'No stops between here and there. Hold on to something.', { speed: 40 }],
  ['race', 'Race the local', 'Ride right beside a moving train.', '9:14 slow, platform 3. You did not need a ticket.', { train: 28 }],
  ['rain', 'First shower', 'Be out on the road when the sky gives up.', 'Every year the city is surprised by the monsoon, which comes every year.', { rain: 25 }],
  ['night', 'Shift change', 'Be awake when the city should not be.', 'It isn’t. It never is.', { night: 20 }],
  ['five', 'Five kilometres', 'Keep going.', 'About one Dadar to Bandra, with detours.', { km: 5 }],
  ['twenty', 'Season pass', 'Ride twenty kilometres in all.', 'Monthly, second class, slightly folded.', { km: 20 }],
  ['dabba', 'Six Sigma', 'Finish a delivery.', 'One mistake in six million deliveries. You are not it.', { dabba: 1 }],
  ['dabba5', 'White topi', 'Finish five deliveries.', 'A dabbawala nodded at you. That never happens.', { dabba: 5 }],
  ['hop', 'Pothole ballet', 'Hop at full tilt.', 'The road has notes. You are learning the tune.', { hop: 1 }],
  ['cow', 'Right of way', 'Wait politely for somebody with horns.', 'She was here first. She will be here after.', { cow: 1 }]
];
