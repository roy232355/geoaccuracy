import numpy as np
import csv
import datetime

# This was copied from my water_correction project to the AccAssess plugin
# project on 23 January 2013. Knowing that may be useful later on. ...but
# probably not.

# TEST DATA


def congalton_table1():
    """
    Error matrix from Congalton 1991 Table 1.

    Used here as an example for testing. See references.txt for full citations.
    """
    mat = np.array(
        [[65, 4, 22, 24], [6, 81, 5, 8], [0, 11, 85, 19], [4, 7, 3, 90]], dtype=int
    ).view(ErrorMatrix)
    return mat


def congalton_table2():
    """
    Error matrix from Congalton 1991 Table 2.

    Used here as an example for testing. See references.txt for full citations.
    """
    sup = np.array(
        [[68, 7, 3, 0], [12, 112, 15, 10], [3, 9, 89, 0], [0, 2, 5, 56]], dtype=int
    ).view(ErrorMatrix)
    return sup


def wundram_table2():
    """
    Supervised classification results from Wundram and Loffler, 2008.

    Used as an example in Pontius and Millones 2011. See references.txt for full
    citations. Used here for testing purposes.
    """
    tab2 = np.array(
        [
            [89, 3, 7, 0, 1],
            [11, 16, 10, 1, 0],
            [2, 14, 60, 2, 0],
            [1, 9, 7, 5, 0],
            [20, 1, 2, 0, 4],
        ],
        dtype=int,
    ).view(ErrorMatrix)
    return tab2


def wundram_table3():
    """
    Unsupervised classification results from Wundram and Loffler, 2008.

    Used as an example in Pontius and Millones 2011. See references.txt for full
    citations. Used here for testing purposes.
    """
    tab3 = np.array(
        [
            [114, 9, 8, 0, 1],
            [5, 23, 11, 1, 0],
            [1, 10, 59, 2, 0],
            [0, 1, 7, 5, 0],
            [3, 0, 1, 0, 4],
        ],
        dtype=int,
    ).view(ErrorMatrix)
    return tab3


def ref_array():
    """
    A randomly generated array for testing.

    This was generated with: ref = np.random.randint(0,5,(10,9)). We need
    consistent results for testing so we don't regenerate it every time.
    """
    ref = np.array(
        [
            [4, 4, 3, 4, 4, 3, 2, 4, 0],
            [4, 2, 0, 3, 0, 3, 0, 3, 3],
            [1, 0, 3, 1, 2, 4, 0, 1, 2],
            [0, 4, 4, 1, 3, 3, 1, 2, 0],
            [3, 0, 1, 0, 0, 1, 3, 2, 2],
            [4, 1, 0, 3, 4, 4, 3, 4, 3],
            [4, 3, 4, 1, 4, 0, 0, 2, 4],
            [0, 4, 2, 1, 1, 4, 4, 4, 4],
            [0, 2, 1, 1, 1, 4, 0, 0, 0],
            [4, 2, 3, 0, 4, 4, 4, 1, 0],
        ],
        dtype=int,
    )
    return ref


def comp_array():
    """
    A randomly altered version of ref_array array for testing.

    This was generated with:
    ref = ref_array()
    comp = ref.copy()
    comp = comp[np.random.rand(*comp.shape) < 0.20] = np.random.randint(0,5)
    That just replaces 20% of the numbers from ref with randomly generated
    integers.
    """
    comp = np.array(
        [
            [4, 4, 3, 4, 1, 1, 2, 4, 0],
            [4, 1, 0, 3, 0, 3, 0, 3, 3],
            [1, 0, 3, 1, 2, 1, 1, 1, 1],
            [0, 4, 4, 1, 1, 3, 1, 2, 0],
            [1, 0, 1, 1, 0, 1, 3, 2, 2],
            [4, 1, 0, 3, 4, 4, 3, 4, 3],
            [1, 3, 4, 1, 1, 1, 0, 2, 4],
            [0, 4, 2, 1, 1, 4, 4, 1, 4],
            [0, 2, 1, 1, 1, 4, 0, 0, 0],
            [4, 2, 3, 0, 1, 4, 1, 1, 0],
        ],
        dtype=int,
    )
    return comp


# END OF TEST DATA


def validate_comparison(reference, comparison):
    """
    Take two arrays and make sure they can be compared by error_matrix.

    Validates that:
    1. Both are numpy arrays.
    2. They have matching shapes.
    3. They are not empty.
    """
    if not isinstance(reference, np.ndarray) or not isinstance(comparison, np.ndarray):
        raise TypeError("Both reference and comparison inputs must be NumPy arrays.")
    if reference.shape != comparison.shape:
        raise ValueError(
            f"Input array shapes do not match: "
            f"{reference.shape} vs {comparison.shape}"
        )
    if reference.size == 0:
        raise ValueError("Input arrays must not be empty.")
    return True


def error_matrix(reference, comparison, categories=None, unclassified=0):
    """
    Take a reference array and a comparison array and return an error matrix.

    >>> em = error_matrix(ref_array(), comp_array())
    >>> int(em.diagonal().sum())
    57
    """
    validate_comparison(reference, comparison)
    idx = np.where((reference != unclassified) & (comparison != unclassified))
    ref_filtered = reference[idx]
    comp_filtered = comparison[idx]
    all_classes = np.unique(np.hstack((ref_filtered, comp_filtered)))
    n = len(all_classes)

    if n == 0:
        em = np.zeros((0, 0), dtype=int).view(ErrorMatrix)
        em.categories = []
        return em

    class_to_idx = {c: i for i, c in enumerate(all_classes)}
    ref_mapped = np.array([class_to_idx[x] for x in ref_filtered], dtype=int)
    comp_mapped = np.array([class_to_idx[x] for x in comp_filtered], dtype=int)

    bin_idx = ref_mapped * n + comp_mapped
    counts = np.bincount(bin_idx, minlength=n * n)
    em = counts.reshape(n, n).view(ErrorMatrix)

    if categories:
        if len(categories) != n:
            raise ValueError(
                f"Length of categories ({len(categories)}) must match the "
                f"number of unique classes found in the data ({n})."
            )
        em.categories = categories
    else:
        em.categories = all_classes.tolist()
    return em


class ErrorMatrix(np.ndarray):
    """
    A subclass of numpy ndarray with methods to produce accuracy measures.

    >>> data = [[65, 4, 22, 24], [6, 81, 5, 8], [0, 11, 85, 19], [4, 7, 3, 90]]
    >>> errmat = ErrorMatrix(np.array(data, dtype=int))
    >>> em_tot = errmat.with_accuracies_and_totals
    >>> em_tot.shape
    (6, 6)

    """

    def __new__(cls, input_array, categories=None, title=None):
        """
        Constructor for new ErrorMatrix objects.

        input_array -- An N x N (square) numpy array or a string representing
        the filepath to a comma delimited csv file contaning an N x N matrix
        with just numbers (no labels or anything). There is currently no shape
        validation so non-square arrays will be accepted but most methods will
        fail or give useless results.

        categories -- A list of strings of length N containing labels for classifaction
        categories. These will be used for labeling outputs.

        title -- A string title for the error matrix that will be useful in identifying
        what classification the error matrix and accuracy measures relate to.
        """
        # Subclassing as described here:
        # http://docs.scipy.org/doc/numpy/user/basics.subclassing.html
        # Deal with a file path being handed in
        if input_array.__class__ == str:
            input_array = np.genfromtxt(input_array, delimiter=",")
        # Input array is an already formed ndarray instance
        # We first cast to be our class type
        obj = np.asarray(input_array).view(cls)
        # add the new attributes to the created instance
        if categories:
            # if categories are given, use them
            obj.categories = categories
        else:
            # if not, just label with numbers starting at 1
            obj.categories = (
                list(range(1, 1 + obj.shape[0])) if len(obj.shape) > 0 else []
            )
        obj.title = title
        # Finally, we must return the newly created object:
        return obj

    def __array_finalize__(self, obj):
        # see InfoArray.__array_finalize__ for comments
        # http://docs.scipy.org/doc/numpy/user/basics.subclassing.html
        if obj is None:
            return
        default_range = list(range(1, 1 + self.shape[0])) if len(self.shape) > 0 else []
        self.categories = getattr(obj, "categories", default_range)
        self.title = getattr(obj, "title", None)

    def round(self, *places):
        """
        If float type, return rounded ErrorMatrix. Otherwise just return self.
        """
        return super(ErrorMatrix, self).round(*places).view(ErrorMatrix)

    @property
    def proportions(self):
        """
        Return the error matrix as proportions.

        Every element of the matrix is devided by the sum of the matrix.

        >>> np.allclose(
        ...     wundram_table2().proportions.diagonal().round(4),
        ...     [0.3358, 0.0604, 0.2264, 0.0189, 0.0151]
        ... )
        True
        """
        return np.nan_to_num(self.astype(float) / self.sum())

    @property
    def proportion_in_reference(self):
        """
        Returns the proportion of pixels that fall into each category for the reference data.

        >>> wundram_table2().proportion_in_reference.round(4)
        ErrorMatrix([0.4642,  0.1623,  0.3245,  0.0302,  0.0189])
        """
        return np.nan_to_num(self.sum(axis=0).astype(float) / self.sum())

    @property
    def proportion_in_comparison(self):
        """
        Returns the proportion of pixels that fall into each category for the comparison data.

        >>> wundram_table2().proportion_in_comparison.round(4)
        ErrorMatrix([0.3774,  0.1434,  0.2943,  0.083 ,  0.1019])
        """
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.nan_to_num(self.sum(axis=1).astype(float) / self.sum())

    def observed_proportions(self, pop_totals=None):
        """
        Transform the matrix from observed samples to observed proportions using
        equation 1 from Pontius and Millones 2011. I'm still a little confused
        about using population totals in stratified random sampling. I need to
        look into that and do some more testing.

        >>> np.allclose(
        ...     wundram_table2().observed_proportions().diagonal().round(4),
        ...     [0.3358, 0.0604, 0.2264, 0.0189, 0.0151]
        ... )
        True
        """
        if pop_totals is None:
            pop_totals = self.sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            term1 = np.nan_to_num(self.astype(float) / self.sum(axis=1))
            term2 = np.nan_to_num(pop_totals / pop_totals.sum().astype(float))
        return term1 * term2

    @property
    def ob_props(self):
        """
        This is just for testing at the moment so I'm not going to explain.
        """
        return self.observed_proportions()

    @property
    def commission(self):
        """
        Returns commission disagreement values for each category.

        For a category i, commission is the total number pixels of in the comparison
        map that, according to the reference map, should have been placed in class i
        but went to other classes instead. So for category i, commission = all
        category i pixels in the comparison map - the pixels that are categorized the
        same in the reference map and the comparison map.

        The following results also confirmed by comparison with column W in the
        SampleMatrix tab of PontiusMatrix24.xlsx spreadsheet from
        http://www.clarku.edu/~rpontius after entering the correct values
        >>> wundram_table2().observed_proportions().commission.round(4)
        ErrorMatrix([0.0415,  0.083 ,  0.0679,  0.0642,  0.0868])
        """
        return self.sum(axis=1) - self.diagonal()

    @property
    def commission_proportion(self):
        """
        Return error of commission as a proportion for each category.

        The following values are consistent with those published in Table 2 of
        Wundram and Loffler 2008
        >>> wundram_table2().commission_proportion.round(4)
        ErrorMatrix([0.11  ,  0.5789,  0.2308,  0.7727,  0.8519])
        """
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.nan_to_num(self.commission.astype(float) / self.sum(axis=1))

    @property
    def omission(self):
        """
        Returns omission disagreement values for each category.

        For a category i, omission is the total number of class i pixels from the
        reference map that ended up in non-i categories in the comparison map. So
        for category i, omission = all category i pixels in the reference map -
        the pixels that were categorized as i in both reference and comparison.

        The following results also confirmed by comparison with column X in the
        PontiusMatrix24.xlsx spreadsheet from http://www.clarku.edu/~rpontius
        >>> wundram_table2().observed_proportions().omission.round(4)
        ErrorMatrix([0.1283,  0.1019,  0.0981,  0.0113,  0.0038])
        """
        return self.sum(axis=0) - self.diagonal()

    @property
    def omission_proportion(self):
        """
        Return error of omission as a proportion for each category.

        The following values are consistent with those published in Table 2 of
        Wundram and Loffler 2008 except that where I calculated a value of 0.375,
        they rounded to 0.37. I'm still pretty sure I'm doing it right.
        >>> wundram_table2().omission_proportion.round(4)
        ErrorMatrix([0.2764,  0.6279,  0.3023,  0.375 ,  0.2   ])
        """
        return np.nan_to_num(self.omission.astype(float) / self.sum(axis=0))

    def quantity_disagreement_for_category(self, category):
        """
        From equation 2 in Pontius and Millones 2011. category is an integer
        index, zero based.
        """
        return abs(self[category].sum() - self.T[category].sum())

    @property
    def quantity_disagreements(self):
        """
        Returns an array of quantity disagreement values. One for each category.
        """
        return abs(self.sum(axis=0) - self.sum(axis=1)).view(np.ndarray)

    @property
    def quantity_disagreement(self):
        """
        Returns a single quantity disagreement value for the error matrix as
        described by equation 3 in Pontius and Millones 2011.

        >>> print(wundram_table2().observed_proportions().quantity_disagreement.round(4))
        0.1358
        """
        return self.quantity_disagreements.sum() / 2

    def allocation_disagreement_for_category(self, category):
        """
        Returns the allocation disagreement value for a category as described
        in equation 4 of Pontuis and Millones 2011.
        """
        return 2 * np.array([self.commission[category], self.omission[category]]).min()

    @property
    def allocation_disagreements(self):
        """
        Returns and array of allocation disagreement values (one for each category)
        as described by equation 4 in Pointius and Millones 2011.
        """
        vals = [
            self.allocation_disagreement_for_category(i) for i in range(self.shape[0])
        ]
        return np.array(vals)

    @property
    def allocation_disagreement(self):
        """
        Returns a single allocation disagreement value for the whole matrix as
        described in equation 5 of Pointius and Millones 2011.

        The print statement here just keeps it from displaying as 0.20749999999999
        >>> print(wundram_table2().observed_proportions().allocation_disagreement.round(4))
        0.2075
        """
        return self.allocation_disagreements.sum() / 2

    @property
    def overall_accuracy(self):
        """
        Calculate total accuacy from an error matrix.

        This rounds to the same value as shown in Congalton 1991 Table 1
        >>> print(congalton_table1().overall_accuracy.round(6))
        73.963134
        """
        return np.float64(
            100.0 * self.astype(float).diagonal().sum() / self.sum().item()
        )

    def users_accuracy(self, category):
        return self.users_accuracies[category]

    @property
    def users_accuracies(self):
        """
        Return the user's accuracy measures for each category.

        Congalton 1991 says, 'if the total number
        of correct pixels in a category is divided by the
        total number of pixels that were classified in that
        category, then this result is a measure of commis-
        sion error. This measure, called "user's accuracy"
        or reliability, is indicative of the probability that a
        pixel classified on the map/image actually repre-
        sents that category on the ground'

        The following values match those given in Congalton 1991
        Table 1 (except these values are not rounded to whole numbers)
        >>> congalton_table1().users_accuracies.round(4)
        ErrorMatrix([56.5217,  81.    ,  73.913 ,  86.5385])
        """
        with np.errstate(divide="ignore", invalid="ignore"):
            u_acc = 100 * self.diagonal().astype(float) / self.sum(axis=1)
            # replace nans with zeros
            if np.isnan(u_acc.sum()):
                u_acc = np.nan_to_num(u_acc)
        return u_acc

    def producers_accuracy(self, category):
        return self.producers_accuracies[category]

    @property
    def producers_accuracies(self):
        """
        Return the producer's accuracy measures for each category.

        Congalton 1991 says, 'This accuracy measure indicates
        the probability of a reference pixel being correctly
        classified and is really a measure of omission error.'

        The following values match those given in Congalton 1991
        Table 1 (except these values are not rounded to whole numbers)
        >>> congalton_table1().producers_accuracies.round(4)
        ErrorMatrix([86.6667,  78.6408,  73.913 ,  63.8298])
        """
        with np.errstate(divide="ignore", invalid="ignore"):
            p_acc = 100 * self.diagonal().astype(float) / self.sum(axis=0)
            # if there are nan values we want to convert to zero
            if np.isnan(p_acc.sum()):
                p_acc = np.nan_to_num(p_acc)
        return p_acc

    @property
    def kappa(self):
        """
        Calculate Cohen's Kappa classification agreement statistic.

        Returns a float between -1.0 and 1.0.
        """
        total = self.sum().item()
        if total == 0:
            return 0.0
        oa = self.diagonal().sum() / total
        row_sums = self.sum(axis=1)
        col_sums = self.sum(axis=0)
        chance = np.dot(row_sums, col_sums) / (total * total)
        if chance == 1.0:
            return 1.0 if oa == 1.0 else 0.0
        return float((oa - chance) / (1.0 - chance))

    @property
    def mcc(self):
        """
        Calculate multiclass Matthews Correlation Coefficient (MCC).

        Returns a float between -1.0 and 1.0.
        """
        total = self.sum().item()
        if total == 0:
            return 0.0
        c = self.diagonal().sum().item()
        row_sums = self.sum(axis=1)
        col_sums = self.sum(axis=0)

        numerator = c * total - np.dot(row_sums, col_sums)

        sum_row_sq = np.sum(row_sums**2)
        sum_col_sq = np.sum(col_sums**2)

        denom_part1 = total * total - sum_row_sq
        denom_part2 = total * total - sum_col_sq

        if denom_part1 <= 0 or denom_part2 <= 0:
            return 0.0

        denominator = np.sqrt(float(denom_part1) * float(denom_part2))
        return float(numerator / denominator)

    @property
    def balanced_accuracy(self):
        """
        Calculate Balanced Accuracy (average of producer's accuracy / recall per class).

        Returns a float percentage between 0.0 and 100.0.
        """
        col_sums = self.sum(axis=0)
        diag = self.diagonal()
        recalls = []
        for i in range(self.shape[0]):
            col_sum = col_sums[i].item()
            if col_sum > 0:
                recalls.append(100.0 * diag[i].item() / col_sum)
        return float(np.mean(recalls)) if recalls else 0.0

    @property
    def f1_scores(self):
        """
        Calculate per-class F1-scores as percentages.

        Returns a NumPy array of F1-scores.
        """
        users = self.users_accuracies
        producers = self.producers_accuracies
        f1 = np.zeros(self.shape[0])
        for i in range(self.shape[0]):
            u = users[i]
            p = producers[i]
            if u + p > 0:
                f1[i] = 2.0 * u * p / (u + p)
        return f1

    @property
    def macro_f1(self):
        """
        Calculate the macro-average F1-score as a percentage.
        """
        f1s = self.f1_scores
        return float(np.mean(f1s)) if f1s.size > 0 else 0.0

    @property
    def rating(self):
        """
        Provide an overall rating based on overall accuracy.
        """
        oa = self.overall_accuracy
        if oa >= 90.0:
            return "Excellent"
        elif oa >= 80.0:
            return "Good"
        elif oa >= 70.0:
            return "Fair"
        else:
            return "Poor"

    @property
    def interpretation(self):
        """
        Return a plain language description of the classification quality.
        """
        r = self.rating
        if r == "Excellent":
            return (
                "The classification shows excellent overall agreement. "
                "The map is highly reliable for spatial planning and decision making."
            )
        elif r == "Good":
            return (
                "The classification shows good overall agreement. "
                "It is reliable for most general applications, though minor errors exist."
            )
        elif r == "Fair":
            return (
                "The classification shows fair overall agreement. "
                "Use with caution, as significant classification errors are present."
            )
        else:
            return (
                "The classification is poor and unreliable. "
                "Significant classification errors are present across multiple classes."
            )

    @property
    def suggestions(self):
        """
        Diagnose performance gaps and return specific suggestions for model improvement.
        """
        suggs = []
        f1s = self.f1_scores
        categories = self.categories or [
            f"Class {i + 1}" for i in range(self.shape[0])
        ]

        # Check overall performance
        if self.overall_accuracy < 85.0:
            suggs.append(
                "Overall accuracy is below the 85% industry standard benchmark."
            )

        # Find lowest performing classes
        poor_classes = []
        for i, name in enumerate(categories):
            if f1s[i] < 75.0:
                poor_classes.append(f"'{name}' (F1: {f1s[i]:.1f}%)")

        if poor_classes:
            suggs.append(
                f"Low classification performance detected for: {', '.join(poor_classes)}. "
                "Consider collecting more training samples or refining the classification parameters "
                "to better distinguish these spectral signatures."
            )
        else:
            suggs.append(
                "All individual categories demonstrate high classification reliability."
            )

        return suggs

    def save_html(self, filepath, metadata=None):
        """
        Generate a beautiful, premium responsive HTML report for the accuracy assessment.
        """
        current_year = datetime.datetime.now().year
        title = self.title or "Classification Assessment"
        oa = self.overall_accuracy
        kp = self.kappa
        ba = self.balanced_accuracy
        mc = self.mcc
        f1_macro = self.macro_f1
        f1s = self.f1_scores
        users = self.users_accuracies
        prods = self.producers_accuracies
        categories = self.categories or [
            f"Class {i + 1}" for i in range(self.shape[0])
        ]

        headers_html = "".join(f"<th>{cat}</th>" for cat in categories)
        totals_col = self.sum(axis=1)
        totals_row = self.sum(axis=0)
        total_pixels = self.sum().item()

        matrix_rows_html = []
        for i, row_cat in enumerate(categories):
            cells_html = "".join(
                f"<td class='{'diag' if i == j else ''}'>{self[i, j].item()}</td>"
                for j in range(self.shape[0])
            )
            users_val = f"{users[i]:.1f}%"
            matrix_rows_html.append(
                f"<tr>"
                f"<td class='row-header'>{row_cat}</td>"
                f"{cells_html}"
                f"<td class='total-cell'>{totals_col[i].item()}</td>"
                f"<td class='metric-cell'>{users_val}</td>"
                f"</tr>"
            )

        totals_cells = "".join(
            f"<td>{totals_row[j].item()}</td>" for j in range(self.shape[0])
        )
        prods_cells = "".join(f"<td>{prods[j]:.1f}%</td>" for j in range(self.shape[0]))

        matrix_rows_html.append(
            f"<tr>"
            f"<td class='row-header total-header'>Totals</td>"
            f"{totals_cells}"
            f"<td class='total-cell grand-total'>{total_pixels}</td>"
            f"<td>-</td>"
            f"</tr>"
        )
        matrix_rows_html.append(
            f"<tr>"
            f"<td class='row-header total-header'>Producer's Acc</td>"
            f"{prods_cells}"
            f"<td>-</td>"
            f"<td class='grand-accuracy'>{oa:.1f}%</td>"
            f"</tr>"
        )

        class_rows_html = []
        for i, cat in enumerate(categories):
            class_rows_html.append(
                f"<tr>"
                f"<td>{cat}</td>"
                f"<td>{users[i]:.1f}%</td>"
                f"<td>{prods[i]:.1f}%</td>"
                f"<td>{f1s[i]:.1f}%</td>"
                f"<td>{totals_row[i].item()}</td>"
                f"</tr>"
            )

        suggs_html = "".join(f"<li>{sugg}</li>" for sugg in self.suggestions)

        meta_html = ""
        if metadata:
            meta_html = "".join(
                f"<div class='meta-item'><strong>{k}:</strong> <span>{v}</span></div>"
                for k, v in metadata.items()
            )

        rating = self.rating
        rating_class = rating.lower()

        html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GeoAccuracy Report - {title}</title>
    <style>
        :root {{
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --text-color: #f1f5f9;
            --text-muted: #94a3b8;
            --border-color: #334155;
            --primary: #38bdf8;
            --primary-hover: #0ea5e9;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --diag-bg: rgba(56, 189, 248, 0.15);
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background-color: var(--bg-color);
            color: var(--text-color);
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.5;
            padding: 2rem 1rem;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        header {{
            margin-bottom: 2rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        h1 {{ font-size: 2rem; font-weight: 700; color: var(--primary); }}
        h2 {{ font-size: 1.5rem; font-weight: 600; margin-bottom: 1rem; color: var(--primary); }}
        .badge {{
            padding: 0.5rem 1rem;
            border-radius: 9999px;
            font-weight: 600;
            font-size: 0.875rem;
            text-transform: uppercase;
        }}
        .badge.excellent {{
            background-color: rgba(16, 185, 129, 0.2);
            color: var(--success);
            border: 1px solid var(--success);
        }}
        .badge.good {{
            background-color: rgba(56, 189, 248, 0.2);
            color: var(--primary);
            border: 1px solid var(--primary);
        }}
        .badge.fair {{
            background-color: rgba(245, 158, 11, 0.2);
            color: var(--warning);
            border: 1px solid var(--warning);
        }}
        .badge.poor {{
            background-color: rgba(239, 68, 68, 0.2);
            color: var(--danger);
            border: 1px solid var(--danger);
        }}

        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}
        .card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 0.75rem;
            padding: 1.5rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
        }}
        .card-val {{ font-size: 2.25rem; font-weight: 800; color: #fff; margin-bottom: 0.25rem; }}
        .card-lbl {{
            font-size: 0.875rem;
            color: var(--text-muted);
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        .section-card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 0.75rem;
            padding: 2rem;
            margin-bottom: 2rem;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0 1.5rem 0;
            font-size: 0.95rem;
        }}
        th, td {{
            padding: 0.75rem 1rem;
            border: 1px solid var(--border-color);
            text-align: center;
        }}
        th {{
            background-color: rgba(255, 255, 255, 0.05);
            font-weight: 600;
        }}
        .row-header {{
            text-align: left;
            font-weight: 600;
            background-color: rgba(255, 255, 255, 0.02);
        }}
        .total-header {{
            font-weight: 700;
        }}
        .total-cell {{
            font-weight: 600;
            background-color: rgba(255, 255, 255, 0.03);
        }}
        .grand-total {{
            font-weight: 700;
            background-color: rgba(255, 255, 255, 0.08);
        }}
        .metric-cell {{
            color: var(--primary);
            font-weight: 600;
        }}
        .grand-accuracy {{
            color: var(--success);
            font-weight: 800;
            background-color: rgba(16, 185, 129, 0.1);
        }}
        .diag {{
            background-color: var(--diag-bg);
            font-weight: 700;
            color: #fff;
        }}

        .interpretation {{
            margin-bottom: 1.5rem;
            font-size: 1.1rem;
            color: #fff;
        }}
        ul.suggestions {{
            list-style-type: none;
        }}
        ul.suggestions li {{
            margin-bottom: 0.75rem;
            padding-left: 1.5rem;
            position: relative;
            color: var(--text-color);
        }}
        ul.suggestions li::before {{
            content: "\\2192";
            position: absolute;
            left: 0;
            color: var(--primary);
            font-weight: bold;
        }}

        .metadata-section {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 1rem;
            margin-top: 1.5rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--border-color);
        }}
        .meta-item {{
            font-size: 0.9rem;
            display: flex;
            justify-content: space-between;
        }}
        .meta-item strong {{ color: var(--text-muted); }}
        .meta-item span {{ color: #fff; text-align: right; word-break: break-all; margin-left: 1rem; }}

        footer {{
            margin-top: 4rem;
            text-align: center;
            font-size: 0.85rem;
            color: var(--text-muted);
            border-top: 1px solid var(--border-color);
            padding-top: 1.5rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>GeoAccuracy Assessment Report</h1>
                <p style="color: var(--text-muted); margin-top: 0.25rem;">{title}</p>
            </div>
            <span class="badge {rating_class}">{rating} Rating</span>
        </header>

        <div class="grid">
            <div class="card">
                <div class="card-val">{oa:.1f}%</div>
                <div class="card-lbl">Overall Accuracy</div>
            </div>
            <div class="card">
                <div class="card-val">{kp:.3f}</div>
                <div class="card-lbl">Cohen's Kappa</div>
            </div>
            <div class="card">
                <div class="card-val">{ba:.1f}%</div>
                <div class="card-lbl">Balanced Accuracy</div>
            </div>
            <div class="card">
                <div class="card-val">{mc:.3f}</div>
                <div class="card-lbl">Matthews Corr (MCC)</div>
            </div>
            <div class="card">
                <div class="card-val">{f1_macro:.1f}%</div>
                <div class="card-lbl">Macro F1-Score</div>
            </div>
        </div>

        <div class="section-card">
            <h2>Confusion Matrix (Pixel Counts)</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Class (Ref \\\\ Comp)</th>
                            {headers_html}
                            <th>Row Totals</th>
                            <th>User's Acc</th>
                        </tr>
                    </thead>
                    <tbody>
                        {matrix_rows_html_str}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="section-card">
            <h2>Category Statistics</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Category</th>
                            <th>User's Acc (Precision)</th>
                            <th>Producer's Acc (Recall)</th>
                            <th>F1-Score</th>
                            <th>Reference Support (Pixels)</th>
                        </tr>
                    </thead>
                    <tbody>
                        {class_rows_html_str}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="section-card">
            <h2>Interpretation & Recommendations</h2>
            <div class="interpretation">{self.interpretation}</div>
            <ul class="suggestions">
                {suggs_html}
            </ul>
        </div>

        <div class="section-card">
            <h2>Report Metadata</h2>
            <div class="metadata-section">
                {meta_html}
            </div>
        </div>

        <footer>
            Generated by GeoAccuracy Plugin for QGIS. &copy; {current_year} Rahul.
        </footer>
    </div>
</body>
</html>
"""
        # Convert list of rows to string
        matrix_rows_html_str = "".join(matrix_rows_html)
        class_rows_html_str = "".join(class_rows_html)
        html_formatted = html_content.format(
            self=self,
            oa=oa,
            kp=kp,
            ba=ba,
            mc=mc,
            f1_macro=f1_macro,
            rating_class=rating_class,
            rating=rating,
            headers_html=headers_html,
            matrix_rows_html_str=matrix_rows_html_str,
            class_rows_html_str=class_rows_html_str,
            suggs_html=suggs_html,
            meta_html=meta_html,
            current_year=current_year,
            title=title,
        )
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_formatted)
        print(f"HTML report successfully generated at {filepath}")

    # ANNOTATED ARRAYS

    def extend(self, row, col, category, corner=None):
        newem = np.vstack((self, row))
        if type(col) in [ErrorMatrix, np.ndarray]:
            col = col.tolist()
        col.append(corner)
        col = np.array([col]).T
        newem = np.hstack((newem, col)).view(ErrorMatrix)
        newem.categories = list(self.categories) + [category]
        newem.title = self.title
        return newem

    @property
    def with_totals(self):
        """
        Returns an array with totals column and row added.

        >>> em_tot = wundram_table2().with_totals
        >>> em_tot.shape
        (6, 6)
        """
        row_tots = self.sum(axis=0)
        col_tots = self.sum(axis=1)
        return self.extend(row_tots, col_tots, "Totals", self.sum())

    @property
    def with_accuracies(self):
        """
        Return ErrorMatrix with accuracies added.
        """
        row = self.producers_accuracies.round().astype(int).tolist()
        col = self.users_accuracies.round().astype(int).tolist()
        corner = int(self.overall_accuracy.round())
        return self.extend(row, col, "Accuracy", corner)

    @property
    def with_accuracies_and_totals(self):
        """
        Returns an array with colums and rows added for totals and user's
        accuracy, producer's accuracy, and overall accuracy.

        These results match those in Congalton 1991. See references.txt for
        the full citation.
        >>> congalton_table1().with_accuracies_and_totals
        ErrorMatrix([[65, 4, 22, 24, 115, 57],
               [6, 81, 5, 8, 100, 81],
               [0, 11, 85, 19, 115, 74],
               [4, 7, 3, 90, 104, 87],
               [75, 103, 115, 141, 434, None],
               [87, 79, 74, 64, None, 74]], dtype=object)

        >>> wundram_table2().with_accuracies_and_totals
        ErrorMatrix([[89, 3, 7, 0, 1, 100, 89],
               [11, 16, 10, 1, 0, 38, 42],
               [2, 14, 60, 2, 0, 78, 77],
               [1, 9, 7, 5, 0, 22, 23],
               [20, 1, 2, 0, 4, 27, 15],
               [123, 43, 86, 8, 5, 265, None],
               [72, 37, 70, 62, 80, None, 66]], dtype=object)
        """
        row = self.producers_accuracies.round().astype(int).tolist()
        col = self.users_accuracies.round().astype(int).tolist()
        row.append(None)
        col.append(None)
        corner = int(self.overall_accuracy.round())
        return self.with_totals.extend(row, col, "Accuracy", corner)

    @property
    def with_column_labels(self):
        """
        Add column labels from self.categories.

        >>> em_col = error_matrix(ref_array(), comp_array()).with_column_labels
        >>> em_col.shape
        (5, 4)

        >>> em_lbl = error_matrix(ref_array(), comp_array(), ['this', 'that', 'other', 'thing'])
        >>> em_lbl.with_accuracies_and_totals.with_column_labels.shape
        (7, 6)

        """
        labels = self.categories
        cols = self.shape[1]
        if cols == len(labels):
            newem = np.vstack((labels, self))
        elif cols == 1 + len(labels):
            newem = np.vstack(([None] + labels, self))
        else:
            raise ValueError(
                "Too many or too few categories for labeling "
                "while trying to label columns."
            )
        newem = newem.view(ErrorMatrix)
        newem.categories = self.categories
        newem.title = self.title
        return newem

    @property
    def with_row_labels(self):
        return self.T.with_column_labels.T

    @property
    def with_labels(self):
        """
        Add labels from self.categories to the matrix so we can export it as csv.

        >>> em = error_matrix(ref_array(), comp_array())
        >>> em.with_labels.shape
        (5, 5)

        >>> error_matrix(2 * ref_array(), 2 * comp_array()).with_totals.with_labels.shape
        (6, 6)

        >>> em_lbl = error_matrix(ref_array(), comp_array(), ['this', 'that', 'other', 'thing'])
        >>> em_lbl.with_accuracies_and_totals.with_labels.shape
        (7, 7)
        """
        return self.with_column_labels.with_row_labels

    # END ANNOTATED ARRAYS

    # OUTPUT

    def save_csv(
        self,
        filepath,
        annotations=["with_accuracies_and_totals", "with_labels"],
        rounding=None,
        metadata=None,
    ):
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            # Write metadata header if provided
            if metadata:
                for key, val in metadata.items():
                    writer.writerow([key, val])
                writer.writerow([])  # spacing separator
            # copy the array so we can annotate it without screwing it up
            arr = self.copy()
            # round if needed
            if rounding:
                arr = arr.round(rounding)
            # annotate as specified
            for a in annotations:
                arr = arr.__getattribute__(a)
            # write the title if there is one
            if self.title:
                writer.writerow([str(self.title)])
            # write the annotated error matrix
            writer.writerows(arr)
            # write an empty row as a spacer
            writer.writerow([""])
            # write quantity and allocation disagreements
            writer.writerow(["Quantity Disagreement", self.quantity_disagreement])
            writer.writerow(["Allocation Disagreement", self.allocation_disagreement])


if __name__ == "__main__":
    import doctest

    doctest.testmod()
