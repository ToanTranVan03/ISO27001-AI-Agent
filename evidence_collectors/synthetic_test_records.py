"""A deliberately tiny reproducible dataset with fictional identifiers and reserved domains."""


def generate(seed: int,count: int) -> list[dict[str,str]]:
    if type(seed) is not int or seed<0 or type(count) is not int or not 1<=count<=500:raise ValueError('Invalid synthetic dataset bounds')
    return [dict(subject_id=f'SYNTHETIC-{seed}-{i}',email=f'synthetic-{seed}-{i}@example.invalid') for i in range(count)]
