
from src.ai import trian, model, generate_training_data
# images, labels = generate_training_data('./datasets/train', 10)

# # Save or use the training data as needed
# print(images.shape)
# print(len(labels))

# trian(model)
trian(model, mode='best_float_model_aug_samples_200_20fps_01_low_loss_loss_289_acc_90', test_id=0)
trian(model, mode='best_float_model_aug_samples_200_20fps_01_low_loss_loss_289_acc_90', test_id=1)
trian(model, mode='best_float_model_aug_samples_200_20fps_01_low_loss_loss_289_acc_90', test_id=2)
