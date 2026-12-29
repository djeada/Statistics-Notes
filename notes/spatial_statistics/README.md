# Spatial Statistics

Places that are close to each other resemble each other. That spoils the usual formulas, and it makes maps possible. The notes build on each other: the first four and *spatial regression* follow a small town on a hot evening, the others a field with 60 soil samples and a forest.

You should know [correlation](../joint_distributions_and_covariance/correlation.md) and [simple regression](../regression/simple_linear_regression.md).

| Note | What it is about | To do |
|---|---|---|
| [Spatial Data and Distance](spatial_data_and_distance.md) | Points, areas and surfaces, distances on a globe, and correlations that change with the borders of the districts. | [exercises](../../exercises/spatial_statistics/spatial_data_and_distance.md), [notebook](../../notebooks/spatial_statistics/spatial_data_and_distance.ipynb) |
| [Spatial Weights](spatial_weights.md) | Who is whose neighbour? Turning a map into a matrix, and how much depends on that choice. | [exercises](../../exercises/spatial_statistics/spatial_weights.md), [notebook](../../notebooks/spatial_statistics/spatial_weights.ipynb) |
| [Spatial Autocorrelation](spatial_autocorrelation.md) | Is it a pattern, or would chance do that too? Moran's $I$, Geary's $C$ and dealing the cards again. | [exercises](../../exercises/spatial_statistics/spatial_autocorrelation.md), [notebook](../../notebooks/spatial_statistics/spatial_autocorrelation.ipynb) |
| [Spatial Regression](spatial_regression.md) | How much cooler does green make a district, if neighbouring districts share their errors? | [exercises](../../exercises/spatial_statistics/spatial_regression.md), [notebook](../../notebooks/spatial_statistics/spatial_regression.ipynb) |
| [Geostatistics](geostatistics.md) | How fast does the similarity of two places fade with distance? The variogram, by hand and from all pairs. | [exercises](../../exercises/spatial_statistics/geostatistics.md), [notebook](../../notebooks/spatial_statistics/geostatistics.ipynb) |
| [Kriging](kriging.md) | What is the phosphorus content where nobody has dug? The best weights, a map, and a map of the uncertainty. | [exercises](../../exercises/spatial_statistics/kriging.md), [notebook](../../notebooks/spatial_statistics/kriging.ipynb) |
| [Point Processes](point_processes.md) | Ninety young beeches on each of three plots. Scattered, clustered, or keeping their distance? | [exercises](../../exercises/spatial_statistics/point_processes.md), [notebook](../../notebooks/spatial_statistics/point_processes.ipynb) |
| [Spatial Validation](spatial_validation.md) | Leaving out one sample at a time says how good the map is next to a sample. How good is it in the next field? | [exercises](../../exercises/spatial_statistics/spatial_validation.md), [notebook](../../notebooks/spatial_statistics/spatial_validation.ipynb) |

The figures and numbers of each note come from the script of the same name in [`scripts/spatial_statistics/`](../../scripts/spatial_statistics/).
