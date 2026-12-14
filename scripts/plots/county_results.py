"""County level agg."""

import pandas as pd
from pyiem.database import get_sqlalchemy_conn, sql_helper
from pyiem.plot.geoplot import MapPlot

from dailyerosion.reference import KG_M2_TO_TON_ACRE


def main():
    """Go Main Go."""
    years = 19.0  # 2008 - 2026
    with get_sqlalchemy_conn("dep") as conn:
        county_totals = pd.read_sql(
            sql_helper("""
            with stats as (
                select huc12_id, sum(avg_loss_kgm2) from water_results_by_huc12
                where scenario_id = 0 and valid > '2008-01-01' GROUP by
                huc12_id
            ), agg as (
            select s.sum * :factor as erosion, ugc, s.huc12_id
            from stats s JOIN
            huc12 h on (s.huc12_id = h.huc12_id) where h.states ~* 'MN'
            )
            select ugc, avg(erosion) / :years as yearly_erosion_ta
            from agg group by ugc
            """),
            conn,
            params={
                "factor": KG_M2_TO_TON_ACRE,
                "years": years,
            },
            index_col="ugc",
        )

    mp = MapPlot(
        title="2008-2026 DEP Sheet+Rill Erosion by Water by County",
        subtitle=(
            f"County mean: {county_totals['yearly_erosion_ta'].mean():.1f} "
            r"$T a^{-1} yr^{-1}$, "
            f" 95%: {county_totals['yearly_erosion_ta'].quantile(0.95):.1f} "
            r"$T a^{-1} yr^{-1}$,"
            f" max: {county_totals['yearly_erosion_ta'].max():.1f} "
            r"$T a^{-1} yr^{-1}$, HUC12 averages aggregated by county"
        ),
        sector="state",
        state="MN",
        logo="dep",
        caption="Daily Erosion Project",
    )
    mp.fill_ugcs(
        county_totals["yearly_erosion_ta"].to_dict(),
        bins=[0, 0.25, 0.5, 0.75, 1, 1.5, 2, 4],
        spacing="proportional",
        lblformat="%.1f",
        ilabel=True,
        title="Sheet+Rill Erosion " r"$T a^{-1} yr^{-1}$",
        cmap="viridis",
        extend="max",
        labelbuffer=0,
    )
    mp.postprocess(filename="MN_watererosion.png")


if __name__ == "__main__":
    main()
