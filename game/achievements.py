"""Achievement definitions and checks."""
ACH = [
 ("first","First Catch","Catch your first fish.",lambda s:s["stats"]["caught"]>=1,50),
 ("ten","10 Fish Caught","Catch 10 fish.",lambda s:s["stats"]["caught"]>=10,100),
 ("fifty","Fifty Fish","Catch 50 fish.",lambda s:s["stats"]["caught"]>=50,300),
 ("golden","Golden Fisher","Catch a Golden Carp.",lambda s:"golden_carp" in s["collection"],200),
 ("legend","Legendary Discovery","Discover a Legendary fish.",lambda s:any(k in s["collection"] for k in ("crystal","eel","arowana","dragon")),600),
 ("rich","Coin Collector","Earn 5000 coins total.",lambda s:s["stats"]["coins_earned"]>=5000,500),
 ("collector","Fish Collector","Discover 10 species.",lambda s:len(s["collection"])>=10,400),
 ("master","Master Angler","Discover all species.",lambda s:len(s["collection"])>=21,5000),
 ("champ","Tournament Champion","Win a fishing tournament.",lambda s:s["stats"].get("tourney_wins",0)>=1,500),
 ("aquarist","Aquarist","Keep 4 fish in your aquarium.",lambda s:len(s["aquarium"]["fish"])>=4,300),
 ("perfect","Perfectionist","Land 5 perfect catches.",lambda s:s["stats"]["perfect"]>=5,250),
]
def check(save):
    new = []
    for aid, name, desc, fn, reward in ACH:
        if aid not in save["achievements"] and fn(save):
            save["achievements"].append(aid); save["coins"] += reward
            new.append((name, reward))
    return new
