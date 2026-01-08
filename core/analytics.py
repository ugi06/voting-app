import pandas as pd
import numpy as np
import math
from scipy.stats import norm
from collections import defaultdict
from config.settings import TIER_RULES

class Analytics:
    @staticmethod
    def calculate_stats(choices):
        if not choices:
            return pd.DataFrame(), pd.DataFrame()

        # Kullanıcı Analizi
        user_stats = defaultdict(lambda: {"votes":0,"A":0,"B":0,"both_good":0,"both_bad":0})
        
        result_stats = defaultdict(lambda: {"wins":0,"losses":0,"matches":0})

        for c in choices:
            u, r = c["user_id"], c["result"]
            # Kullanıcı stats
            user_stats[u]["votes"] += 1
            if r in user_stats[u]: user_stats[u][r] += 1
            
            # NFT stats
            result_stats[c["img_a"]]["matches"] += 1
            result_stats[c["img_b"]]["matches"] += 1
            if r == "A":
                result_stats[c["img_a"]]["wins"] += 1
                result_stats[c["img_b"]]["losses"] += 1
            elif r == "B":
                result_stats[c["img_b"]]["wins"] += 1
                result_stats[c["img_a"]]["losses"] += 1

        user_df = pd.DataFrame([{"user_id": k, **v} for k, v in user_stats.items()])
        n_df = pd.DataFrame([{"NFT": k, **v} for k, v in result_stats.items()])
        
        if not n_df.empty:
            n_df["win_rate"] = n_df["wins"] / n_df["matches"]
            n_df["score"] = n_df["win_rate"] * n_df["matches"].apply(lambda x: math.log(x + 1))
            
            # Tier
            score_list = n_df["score"].tolist()
            n_df[["Tier","Price_ETH","Royalties_Pct","Max_Copies"]] = n_df["score"].apply(
                lambda x: Analytics.get_tier_details(score_list, x)
            )

        return user_df, n_df

    @staticmethod
    def get_tier_details(score_list, score):
        sorted_scores = sorted(score_list, reverse=True)
        rank = sorted_scores.index(score) + 1
        percentile = rank / len(score_list)
        
        for tier, rules in TIER_RULES.items():
            if percentile <= rules["percentile"]:
                return pd.Series([tier, rules["price"], rules["royalty"], rules["copies"]])
        return pd.Series(["Base", 0.02, 5, 10])