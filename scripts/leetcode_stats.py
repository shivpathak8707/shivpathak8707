
import json
import urllib.request

USERNAME = "Shivnandan_Pathak"

query = """
query userStats($username: String!) {
  matchedUser(username: $username) {
    submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
      }
    }
    userCalendar {
      totalActiveDays
    }
  }
  userContestRanking(username: $username) {
    attendedContestsCount
    rating
  }
  userContestRankingHistory(username: $username) {
    attended
    rating
  }
}
"""

payload = json.dumps({
    "query": query,
    "variables": {"username": USERNAME}
}).encode()

request = urllib.request.Request(
    "https://leetcode.com/graphql/",
    data=payload,
    headers={
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0",
        "Referer": f"https://leetcode.com/u/{USERNAME}/"
    }
)

with urllib.request.urlopen(request, timeout=30) as response:
    result = json.load(response)

if result.get("errors"):
    raise RuntimeError(result["errors"])

data = result["data"]
user = data["matchedUser"]

solved = next(
    item["count"]
    for item in user["submitStatsGlobal"]["acSubmissionNum"]
    if item["difficulty"] == "All"
)

active_days = user["userCalendar"]["totalActiveDays"]

contest = data.get("userContestRanking") or {}
attended = contest.get("attendedContestsCount", 0)

rating = contest.get("rating")
rating_text = round(rating) if rating is not None else "N/A"

history = data.get("userContestRankingHistory") or []

ratings = [
    item["rating"]
    for item in history
    if item["attended"] and item["rating"] is not None
]

if rating is not None:
    ratings.append(rating)

max_rating = round(max(ratings)) if ratings else "N/A"

svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="650" height="350" viewBox="0 0 650 350">

  <rect x="1" y="1" width="648" height="348"
        rx="16" fill="#000000" stroke="#333333"/>

  <g font-family="Arial, Helvetica, sans-serif"
     text-anchor="middle">

    <text x="325" y="37" font-size="21"
          font-weight="bold" fill="#FFFFFF">
      LeetCode Statistics
    </text>

    <rect x="20" y="58" width="295" height="118"
          rx="12" fill="#111111" stroke="#333333"/>

    <rect x="335" y="58" width="295" height="118"
          rx="12" fill="#111111" stroke="#333333"/>

    <rect x="20" y="190" width="295" height="118"
          rx="12" fill="#111111" stroke="#333333"/>

    <rect x="335" y="190" width="295" height="118"
          rx="12" fill="#111111" stroke="#333333"/>

    <g font-size="38" font-weight="bold" fill="#FFFFFF">
      <text x="167" y="115">{solved}</text>
      <text x="482" y="115">{active_days}</text>
      <text x="167" y="247">{attended}</text>
      <text x="482" y="247">{rating_text}</text>
    </g>

    <g font-size="16" fill="#E5E5E5">
      <text x="167" y="145">Questions Solved</text>
      <text x="482" y="145">Active Days</text>
      <text x="167" y="277">Contests Attended</text>
      <text x="482" y="277">Contest Rating</text>
    </g>

    <text x="482" y="296" font-size="11" fill="#999999">
      Max Rating: {max_rating}
    </text>

    <text x="325" y="334" font-size="12" fill="#999999">
      LeetCode | @{USERNAME}
    </text>

  </g>
</svg>
"""

with open("leetcode-stats.svg", "w", encoding="utf-8") as file:
    file.write(svg)

print("LeetCode statistics updated successfully.")
print(f"Username: {USERNAME}")
print(f"Questions Solved: {solved}")
print(f"Active Days: {active_days}")
print(f"Contests Attended: {attended}")
print(f"Contest Rating: {rating_text}")
print(f"Maximum Rating: {max_rating}")
