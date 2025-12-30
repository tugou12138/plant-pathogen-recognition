import tensorflow as tf
from tensorflow.keras import layers, models
import matplotlib.pyplot as plt
import numpy as np

# 1. 定义生成器
def build_generator():
    model = tf.keras.Sequential([
        layers.Dense(256, input_dim=100),
        layers.LeakyReLU(alpha=0.2),
        layers.Dense(512),
        layers.BatchNormalization(),
        layers.LeakyReLU(alpha=0.2),
        layers.Dense(1024, activation='tanh'),
        layers.Reshape((32, 32, 1))
    ])
    return model


# 2. 定义判别器
def build_discriminator():
    model = tf.keras.Sequential([
        layers.Flatten(input_shape=(32, 32, 1)),
        layers.Dense(512),
        layers.LeakyReLU(alpha=0.2),
        layers.Dense(256),
        layers.LeakyReLU(alpha=0.2),
        layers.Dense(1, activation='sigmoid')
    ])
    return model


# 3. 训练函数
def train_step(images, batch_size, generator, discriminator, optimizer_G, optimizer_D):
    noise = tf.random.normal([batch_size, 100])
    with tf.GradientTape(persistent=True) as gen_tape, tf.GradientTape(persistent=True) as disc_tape:
        generated_images = generator(noise, training=True)

        real_output = discriminator(images, training=True)
        fake_output = discriminator(generated_images, training=True)

        # 使用交叉熵损失
        gen_loss = generator_loss(fake_output)
        disc_loss = discriminator_loss(real_output, fake_output)

    gradients_of_generator = gen_tape.gradient(gen_loss, generator.trainable_variables)
    gradients_of_discriminator = disc_tape.gradient(disc_loss, discriminator.trainable_variables)

    optimizer_G.apply_gradients(zip(gradients_of_generator, generator.trainable_variables))
    optimizer_D.apply_gradients(zip(gradients_of_discriminator, discriminator.trainable_variables))

    return gen_loss, disc_loss


# 4. 损失函数
def generator_loss(fake_output):
    return tf.keras.losses.BinaryCrossentropy(from_logits=True)(tf.ones_like(fake_output), fake_output)


def discriminator_loss(real_output, fake_output):
    real_loss = tf.keras.losses.BinaryCrossentropy(from_logits=True)(tf.ones_like(real_output), real_output)
    fake_loss = tf.keras.losses.BinaryCrossentropy(from_logits=True)(tf.zeros_like(fake_output), fake_output)
    return real_loss + fake_loss


# 5. 训练循环
def train_gan(generator, discriminator, optimizer_G, optimizer_D, dataset, epochs=5000, batch_size=64):
    for epoch in range(epochs):
        for real_images in dataset:
            real_images = real_images.numpy()  # 转为numpy array
            real_images = tf.convert_to_tensor(real_images)
            gen_loss, disc_loss = train_step(real_images, batch_size, generator, discriminator, optimizer_G,
                                             optimizer_D)

        # 每1000轮可视化结果
        if epoch % 1000 == 0:
            noise = tf.random.normal([1, 100])
            generated_image = generator(noise, training=False)
            plt.imshow(generated_image[0, :, :, 0], cmap='gray')
            plt.title(f"TensorFlow Epoch {epoch}")
            plt.show()


# 6. 数据准备与训练
def prepare_data():
    # 生成一个假数据集
    data = np.random.random((1000, 32, 32, 1))
    return tf.data.Dataset.from_tensor_slices(data).batch(64)


if __name__ == "__main__":
    generator = build_generator()
    discriminator = build_discriminator()

    optimizer_G = tf.optimizers.Adam(learning_rate=0.0002)
    optimizer_D = tf.optimizers.Adam(learning_rate=0.0002)

    dataset = prepare_data()
    train_gan(generator, discriminator, optimizer_G, optimizer_D, dataset)
