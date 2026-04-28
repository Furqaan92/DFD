import tensorflow as tf
from tensorflow.keras import layers


IMGWIDTH = 256


def build_meso4() -> tf.keras.Model:
    x = layers.Input(shape=(IMGWIDTH, IMGWIDTH, 3))

    x1 = layers.Conv2D(8, (3, 3), padding="same", activation="relu")(x)
    x1 = layers.BatchNormalization()(x1)
    x1 = layers.MaxPooling2D(pool_size=(2, 2), padding="same")(x1)

    x2 = layers.Conv2D(8, (5, 5), padding="same", activation="relu")(x1)
    x2 = layers.BatchNormalization()(x2)
    x2 = layers.MaxPooling2D(pool_size=(2, 2), padding="same")(x2)

    x3 = layers.Conv2D(16, (5, 5), padding="same", activation="relu")(x2)
    x3 = layers.BatchNormalization()(x3)
    x3 = layers.MaxPooling2D(pool_size=(2, 2), padding="same")(x3)

    x4 = layers.Conv2D(16, (5, 5), padding="same", activation="relu")(x3)
    x4 = layers.BatchNormalization()(x4)
    x4 = layers.MaxPooling2D(pool_size=(4, 4), padding="same")(x4)

    y = layers.Flatten()(x4)
    y = layers.Dropout(0.5)(y)
    y = layers.Dense(16)(y)
    y = layers.LeakyReLU(alpha=0.1)(y)
    y = layers.Dropout(0.5)(y)
    y = layers.Dense(1, activation="sigmoid")(y)

    return tf.keras.Model(inputs=x, outputs=y)


def _inception_layer(a: int, b: int, c: int, d: int):
    def func(x):
        x1 = layers.Conv2D(a, (1, 1), padding="same", activation="relu")(x)

        x2 = layers.Conv2D(b, (1, 1), padding="same", activation="relu")(x)
        x2 = layers.Conv2D(b, (3, 3), padding="same", activation="relu")(x2)

        x3 = layers.Conv2D(c, (1, 1), padding="same", activation="relu")(x)
        x3 = layers.Conv2D(
            c, (3, 3), dilation_rate=2, strides=1, padding="same", activation="relu"
        )(x3)

        x4 = layers.Conv2D(d, (1, 1), padding="same", activation="relu")(x)
        x4 = layers.Conv2D(
            d, (3, 3), dilation_rate=3, strides=1, padding="same", activation="relu"
        )(x4)

        return layers.Concatenate(axis=-1)([x1, x2, x3, x4])

    return func


def build_mesoinception4() -> tf.keras.Model:
    x = layers.Input(shape=(IMGWIDTH, IMGWIDTH, 3))

    x1 = _inception_layer(1, 4, 4, 2)(x)
    x1 = layers.BatchNormalization()(x1)
    x1 = layers.MaxPooling2D(pool_size=(2, 2), padding="same")(x1)

    x2 = _inception_layer(2, 4, 4, 2)(x1)
    x2 = layers.BatchNormalization()(x2)
    x2 = layers.MaxPooling2D(pool_size=(2, 2), padding="same")(x2)

    x3 = layers.Conv2D(16, (5, 5), padding="same", activation="relu")(x2)
    x3 = layers.BatchNormalization()(x3)
    x3 = layers.MaxPooling2D(pool_size=(2, 2), padding="same")(x3)

    x4 = layers.Conv2D(16, (5, 5), padding="same", activation="relu")(x3)
    x4 = layers.BatchNormalization()(x4)
    x4 = layers.MaxPooling2D(pool_size=(4, 4), padding="same")(x4)

    y = layers.Flatten()(x4)
    y = layers.Dropout(0.5)(y)
    y = layers.Dense(16)(y)
    y = layers.LeakyReLU(alpha=0.1)(y)
    y = layers.Dropout(0.5)(y)
    y = layers.Dense(1, activation="sigmoid")(y)

    return tf.keras.Model(inputs=x, outputs=y)

