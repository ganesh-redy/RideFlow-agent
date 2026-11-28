import pandas as pd

df = pd.read_csv("data/driver_ride_history.csv")

df["fare_per_km"] = (
    df["fare_amount"] / df["distance_km"]
)

print("\nAcceptance by fare per km:")

df["fare_group"] = pd.qcut(
    df["fare_per_km"],
    q=5,
    duplicates="drop"
)

print(
    df.groupby(
        "fare_group",
        observed=True
    )["accepted"].mean().round(3)
)

print("\nOverall acceptance:")
print(df["accepted"].value_counts(normalize=True))

print("\nAcceptance by vehicle:")
print(df.groupby("vehicle_type")["accepted"].mean())

print("\nDriver-level acceptance:")
print(
    df.groupby("driver_id")["accepted"]
    .agg(["count", "mean"])
    .round(3)
)

print("\nAcceptance by pickup distance:")
print(
    pd.cut(df["pickup_distance_km"], bins=5)
    .groupby(pd.cut(df["pickup_distance_km"], bins=5), observed=True)
    .apply(lambda x: df.loc[x.index, "accepted"].mean())
)

print("\nAcceptance by fare per km:")
df["fare_per_km"] = df["fare_amount"] / df["distance_km"]

print(
    pd.cut(df["fare_per_km"], bins=5)
    .groupby(pd.cut(df["fare_per_km"], bins=5), observed=True)
    .apply(lambda x: df.loc[x.index, "accepted"].mean())
)

















