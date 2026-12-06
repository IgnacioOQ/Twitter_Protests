"""The BLM file registry: every Drive file the BLM pipeline reads or writes.

Paths are relative to the BLM pipeline root on Drive. Declare a file here
before any notebook reads or writes it, then regenerate the Drive tree in
blm/BLM_PIPELINE.md with `python tools/render_drive_tree.py blm --write blm/BLM_PIPELINE.md`.

Inputs are the processed files selected on 2026-12-05 (blm/BLM_LEGACY.md),
copied from the legacy folder "BLM Twitter Code Repository". Every one of
them identifies people. Outputs are those of the stages confirmed on
2026-12-05 (blm/BLM_PIPELINE.md); no notebook writes them yet.
"""

from src.common.artifacts import EVERY_NOTEBOOK, LEGACY_COPY, Artifact

ARTIFACTS = (
    Artifact(
        key="network_data",
        path="inputs/CoreData/network_data.csv",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/network_data.csv",
        description="Retweet edge list with tweet and user ids and screen names.",
    ),
    Artifact(
        key="content_data",
        path="inputs/CoreData/content_data",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/content_data",
        description="Original tweets: ids, author, date, text, hashtags, URLs.",
    ),
    Artifact(
        key="content_data_full",
        path="inputs/CoreData/content_data_full",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/content_data_full",
        description="Original tweets with author profile fields (predecessor of the v2 file).",
    ),
    Artifact(
        key="content_data_full_v2",
        path="inputs/CoreData/content_data_full_v2",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/content_data_full_v2",
        description="Original tweets with author names, bios, locations and counts.",
    ),
    Artifact(
        key="users_data",
        path="inputs/CoreData/users_data",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/users_data",
        description="One record per user: id, screen name, profile fields.",
    ),
    Artifact(
        key="rt_geolocation_data",
        path="inputs/CoreData/rt_geolocation_data",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/rt_geolocation_data",
        description="Retweets with coordinates or place.",
    ),
    Artifact(
        key="tweet_retweet",
        path="inputs/CoreData/tweet_retweet.pickle",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/tweet_retweet.pickle",
        description="Tweet id to retweeting users and dates.",
    ),
    Artifact(
        key="tweet_retweet_v2",
        path="inputs/CoreData/tweet_retweet_v2.pickle",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/tweet_retweet_v2.pickle",
        description="Tweet id to retweeting users and dates, second version.",
    ),
    Artifact(
        key="tweet_data_points",
        path="inputs/CoreData/tweet_data_points.pickle",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/tweet_data_points.pickle",
        description="Tweet records keyed by id, with retweets.",
    ),
    Artifact(
        key="author_stats_dict",
        path="inputs/CoreData/author_stats_dict.pickle",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/CoreData/author_stats_dict.pickle",
        description="Per-author statistics and profile fields.",
    ),
    Artifact(
        key="clustering_all",
        path="inputs/NetworksCommunities/clustering_all.csv",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/NetworksCommunities/clustering_all.csv",
        description="Every network node with cluster, subcluster and PageRank.",
    ),
    Artifact(
        key="clustering_valid_clusters",
        path="inputs/NetworksCommunities/clustering_valid_clusters.csv",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/NetworksCommunities/clustering_valid_clusters.csv",
        description="Nodes in major clusters.",
    ),
    Artifact(
        key="clustering_valid_subclusters",
        path="inputs/NetworksCommunities/clustering_valid_subclusters.csv",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/NetworksCommunities/clustering_valid_subclusters.csv",
        description="Nodes in major clusters and subclusters.",
    ),
    Artifact(
        key="usa_protest_events",
        path="inputs/NetworksCommunities/USA_2020_2021_Feb12.csv",
        kind="input",
        written_by=LEGACY_COPY,
        source="BLM Twitter Code Repository/NetworksCommunities/USA_2020_2021_Feb12.csv",
        description="Exogenous US protest-event data.",
    ),
    # 02_network
    Artifact(
        key="retweet_network",
        path="data/02_network/retweet_network_edges.parquet",
        kind="derived",
        written_by="02/01",
        description="Weighted author-to-retweeter edge list of the network's giant strong component, as the legacy built it.",
    ),
    Artifact(
        key="community_membership",
        path="data/02_network/community_membership.csv",
        kind="derived",
        written_by="02/01",
        description="User to cluster and subcluster, from the legacy clustering tables.",
    ),
    # 03_corpora
    Artifact(
        key="community_day_corpus",
        path="data/03_corpora/community_day_corpus.parquet",
        kind="derived",
        written_by="03/01",
        description="Original-tweet text grouped by community and day.",
    ),
    # 04_topics
    Artifact(
        key="nmf_models",
        path="models/04_topics/",
        kind="model",
        written_by="04/01",
        description="NMF topic models, one per number of topics.",
    ),
    Artifact(
        key="topic_loadings",
        path="data/04_topics/topic_loadings_by_community_day.parquet",
        kind="derived",
        written_by="04/01",
        description="Topic loadings by community and day.",
    ),
    # 05_timeseries
    Artifact(
        key="daily_series",
        path="data/05_timeseries/daily_series_by_cluster.csv",
        kind="derived",
        written_by="05/01",
        description="Daily tweet and retweet counts per cluster, and daily protest events.",
    ),
    Artifact(
        key="var_results",
        path="data/05_timeseries/var_results/",
        kind="derived",
        written_by="05/02",
        description="VAR fits and impulse responses.",
    ),
    Artifact(
        key="runs",
        path="runs/",
        kind="report",
        written_by=EVERY_NOTEBOOK,
        description="Aggregate run reports, one JSON per notebook run.",
    ),
)
